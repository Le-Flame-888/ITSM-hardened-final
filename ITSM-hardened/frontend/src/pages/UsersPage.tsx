import React, { useState, useMemo } from 'react';
import { useUsers, useCreateUser, useUpdateUser, useDeleteUser } from '@/hooks/useUsers';
import { useDirections } from '@/hooks/useOrganizations';
import { useAuthStore } from '@/stores/authStore';
import type { User, UserRole } from '@/types/index';
import { Users, Plus, X, Search, Edit3, Trash2, Shield, ShieldCheck, ShieldAlert, UserCog, Eye, Mail, Building2, AlertTriangle } from 'lucide-react';
import { cn } from '@/lib/utils';

const ROLE_CONFIG: Record<UserRole, { label: string; color: string; bg: string; icon: typeof Shield }> = {
  super_admin: { label: 'Super Admin', color: 'text-red-700 dark:text-red-400', bg: 'bg-red-100 dark:bg-red-900/30', icon: ShieldAlert },
  it_admin: { label: 'Admin IT', color: 'text-orange-700 dark:text-orange-400', bg: 'bg-orange-100 dark:bg-orange-900/30', icon: ShieldCheck },
  it_operator: { label: 'Opérateur IT', color: 'text-blue-700 dark:text-blue-400', bg: 'bg-blue-100 dark:bg-blue-900/30', icon: UserCog },
  service_manager: { label: 'Chef de Service', color: 'text-purple-700 dark:text-purple-400', bg: 'bg-purple-100 dark:bg-purple-900/30', icon: Shield },
  auditor: { label: 'Auditeur', color: 'text-teal-700 dark:text-teal-400', bg: 'bg-teal-100 dark:bg-teal-900/30', icon: Eye },
  employee: { label: 'Employé', color: 'text-gray-600 dark:text-gray-400', bg: 'bg-gray-100 dark:bg-gray-800', icon: Users },
};

const UsersPage: React.FC = () => {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [roleFilter, setRoleFilter] = useState<UserRole | ''>('');

  const { data: users, isLoading, isError } = useUsers();
  const { data: directions } = useDirections();
  const createUser = useCreateUser();
  const updateUser = useUpdateUser();
  const deleteUser = useDeleteUser();
  const { user: currentUser } = useAuthStore();

  const directionsArray = Array.isArray(directions) 
    ? directions 
    : (directions as any)?.results || [];

  const [formData, setFormData] = useState({
    email: '',
    password: '',
    nom: '',
    prenom: '',
    role: 'employee' as UserRole,
    direction: '',
  });

  const usersArray = useMemo(() => {
    return Array.isArray(users) ? users : (users as any)?.results || [];
  }, [users]);

  const filteredUsers = useMemo(() => {
    return usersArray.filter((u: any) => {
      const matchesSearch = searchTerm === '' ||
        u.nom.toLowerCase().includes(searchTerm.toLowerCase()) ||
        u.prenom.toLowerCase().includes(searchTerm.toLowerCase()) ||
        u.email.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesRole = roleFilter === '' || u.role === roleFilter;
      return matchesSearch && matchesRole;
    });
  }, [usersArray, searchTerm, roleFilter]);

  const roleCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    usersArray.forEach((u: any) => { counts[u.role] = (counts[u.role] || 0) + 1; });
    return counts;
  }, [usersArray]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const payload = { ...formData };
    if (!payload.direction) delete (payload as any).direction;
    await createUser.mutateAsync(payload);
    setShowCreateModal(false);
    resetForm();
  };

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingUser) return;
    const { password, ...data } = formData;
    const payload = { ...data };
    if (!payload.direction) delete (payload as any).direction;
    await updateUser.mutateAsync({ id: editingUser.id, data: payload });
    setEditingUser(null);
    resetForm();
  };

  const handleDelete = async (id: string) => {
    if (window.confirm('Supprimer cet utilisateur ? Cette action est irréversible.')) {
      await deleteUser.mutateAsync(id);
    }
  };

  const openEdit = (user: User) => {
    setFormData({
      email: user.email,
      password: '',
      nom: user.nom,
      prenom: user.prenom,
      role: user.role,
      direction: user.direction || '',
    });
    setEditingUser(user);
  };

  const resetForm = () => {
    setFormData({ email: '', password: '', nom: '', prenom: '', role: 'employee', direction: '' });
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' });
  };

  if (isError) {
    return (
      <div className="p-8 text-center bg-red-50 dark:bg-red-900/20 rounded-2xl border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400">
        <AlertTriangle size={32} className="mx-auto mb-2" />
        <p className="font-semibold">Erreur lors du chargement des utilisateurs</p>
        <p className="text-sm">Vérifiez votre connexion au serveur.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4">
        <div className="space-y-1.5">
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
              <Users size={20} className="text-white" />
            </div>
            <div>
              <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Utilisateurs</h1>
              <p className="text-sm text-gray-500 dark:text-gray-400">{usersArray.length} utilisateurs enregistrés dans le système.</p>
            </div>
          </div>
        </div>
        <button
          onClick={() => { resetForm(); setShowCreateModal(true); }}
          className="flex items-center justify-center space-x-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm hover:shadow-md"
        >
          <Plus size={18} />
          <span>Nouvel Utilisateur</span>
        </button>
      </div>

      {/* Toolbar */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center">
        <div className="relative grow sm:max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
          <input
            type="text"
            placeholder="Rechercher par nom, prénom, email..."
            className="form-input pl-10"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <select
          className="form-input w-full sm:w-48"
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value as UserRole | '')}
        >
          <option value="">Tous les rôles</option>
          {Object.entries(ROLE_CONFIG).map(([key, cfg]) => (
            <option key={key} value={key}>{cfg.label} ({roleCounts[key] || 0})</option>
          ))}
        </select>
      </div>

      {/* User Cards Grid */}
      {isLoading ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center space-y-2">
            <div className="h-8 w-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
            <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Chargement...</span>
          </div>
        </div>
      ) : filteredUsers.length === 0 ? (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 p-12 text-center">
          <Users size={48} className="text-gray-300 dark:text-gray-600 mx-auto mb-3" />
          <p className="font-semibold text-gray-900 dark:text-white">Aucun utilisateur trouvé</p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Modifiez vos filtres ou créez un nouvel utilisateur</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filteredUsers.map((user: any) => {
            const roleConfig = ROLE_CONFIG[user.role as UserRole] || ROLE_CONFIG.employee;
            const RoleIcon = roleConfig.icon;
            const isCurrentUser = currentUser?.id === user.id;

            return (
              <div
                key={user.id}
                className={cn(
                  "bg-white dark:bg-gray-900 rounded-xl border shadow-sm hover:shadow-md transition-all duration-200 overflow-hidden group",
                  isCurrentUser ? "border-blue-200 dark:border-blue-800 ring-1 ring-blue-100 dark:ring-blue-900/50" : "border-gray-100 dark:border-gray-800"
                )}
              >
                {/* Card Header */}
                <div className="p-5">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center space-x-3">
                      <div className="h-11 w-11 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white text-sm font-bold shadow-md">
                        {user.prenom?.[0]}{user.nom?.[0]}
                      </div>
                      <div>
                        <div className="flex items-center space-x-1.5">
                          <h3 className="font-bold text-gray-900 dark:text-white text-sm">{user.prenom} {user.nom}</h3>
                          {isCurrentUser && (
                            <span className="px-1.5 py-0.5 rounded text-[9px] font-bold bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400">Vous</span>
                          )}
                        </div>
                        <p className="text-xs text-gray-500 dark:text-gray-400 flex items-center space-x-1 mt-0.5">
                          <Mail size={10} />
                          <span>{user.email}</span>
                        </p>
                      </div>
                    </div>
                    <span className={cn("px-2 py-1 rounded-full text-[10px] font-bold flex items-center space-x-1", roleConfig.bg, roleConfig.color)}>
                      <RoleIcon size={10} />
                      <span>{roleConfig.label}</span>
                    </span>
                  </div>

                  {/* User Details */}
                  <div className="mt-4 space-y-2">
                    {user.direction_detail && (
                      <div className="flex items-center space-x-2 text-xs text-gray-600 dark:text-gray-400">
                        <Building2 size={12} className="text-gray-400 dark:text-gray-500" />
                        <span>{user.direction_detail.nom}</span>
                      </div>
                    )}
                    <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
                      <span>Inscrit le {formatDate(user.created_at)}</span>
                      <span className={cn(
                        "px-2 py-0.5 rounded-full text-[10px] font-bold",
                        user.is_active ? "bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400" : "bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400"
                      )}>
                        {user.is_active ? 'Actif' : 'Inactif'}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Card Actions */}
                <div className="px-5 py-3 bg-gray-50 dark:bg-gray-800/50 border-t border-gray-100 dark:border-gray-800 flex items-center justify-end space-x-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button
                    onClick={() => openEdit(user)}
                    className="flex items-center space-x-1 text-xs font-semibold text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 px-2 py-1 rounded hover:bg-blue-50 dark:hover:bg-blue-900/30 transition-colors"
                  >
                    <Edit3 size={12} />
                    <span>Modifier</span>
                  </button>
                  {!isCurrentUser && (
                    <button
                      onClick={() => handleDelete(user.id)}
                      disabled={deleteUser.isPending}
                      className="flex items-center space-x-1 text-xs font-semibold text-red-500 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 px-2 py-1 rounded hover:bg-red-50 dark:hover:bg-red-900/30 transition-colors disabled:opacity-50"
                    >
                      <Trash2 size={12} />
                      <span>Supprimer</span>
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Create / Edit Modal */}
      {(showCreateModal || editingUser) && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto animate-in fade-in zoom-in-95 duration-200 border border-transparent dark:border-gray-800">
            <div className="p-6 border-b border-gray-200 dark:border-gray-800">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold text-gray-900 dark:text-white">
                  {editingUser ? 'Modifier l\'utilisateur' : 'Nouvel Utilisateur'}
                </h2>
                <button
                  onClick={() => { setShowCreateModal(false); setEditingUser(null); resetForm(); }}
                  className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                >
                  <X size={20} className="text-gray-500 dark:text-gray-400" />
                </button>
              </div>
            </div>
            <form onSubmit={editingUser ? handleUpdate : handleCreate} className="p-6 space-y-5">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Prénom *</label>
                  <input
                    type="text"
                    required
                    className="form-input"
                    placeholder="Ahmed"
                    value={formData.prenom}
                    onChange={(e) => setFormData(prev => ({ ...prev, prenom: e.target.value }))}
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Nom *</label>
                  <input
                    type="text"
                    required
                    className="form-input"
                    placeholder="Bensalah"
                    value={formData.nom}
                    onChange={(e) => setFormData(prev => ({ ...prev, nom: e.target.value }))}
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Email *</label>
                <input
                  type="email"
                  required
                  className="form-input"
                  placeholder="ahmed.bensalah@tourisme.gov.ma"
                  value={formData.email}
                  onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                  disabled={!!editingUser}
                />
              </div>
              {!editingUser && (
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Mot de passe *</label>
                  <input
                    type="password"
                    required={!editingUser}
                    className="form-input"
                    placeholder="Min. 12 caractères, 1 majuscule, 1 chiffre, 1 spécial"
                    value={formData.password}
                    onChange={(e) => setFormData(prev => ({ ...prev, password: e.target.value }))}
                  />
                </div>
              )}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Rôle *</label>
                  <select
                    required
                    className="form-input"
                    value={formData.role}
                    onChange={(e) => setFormData(prev => ({ ...prev, role: e.target.value as UserRole }))}
                  >
                    {Object.entries(ROLE_CONFIG).map(([key, cfg]) => (
                      <option key={key} value={key}>{cfg.label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Direction</label>
                  <select
                    className="form-input"
                    value={formData.direction}
                    onChange={(e) => setFormData(prev => ({ ...prev, direction: e.target.value }))}
                  >
                    <option value="">Aucune direction</option>
                    {directionsArray.map((dir: any) => (
                      <option key={dir.id} value={dir.id}>{dir.nom}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="flex items-center justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => { setShowCreateModal(false); setEditingUser(null); resetForm(); }}
                  className="px-4 py-2 text-sm font-semibold text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  disabled={createUser.isPending || updateUser.isPending}
                  className="px-4 py-2 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors shadow-sm disabled:opacity-50"
                >
                  {(createUser.isPending || updateUser.isPending) ? 'En cours...' : editingUser ? 'Mettre à jour' : 'Créer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default UsersPage;
