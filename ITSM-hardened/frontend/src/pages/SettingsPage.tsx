import { PALETTES, usePreferencesStore } from '@/stores/preferencesStore';
import React, { useEffect, useRef, useState } from 'react';
import { useAuthStore } from '@/stores/authStore';
import { Settings, Moon, Sun, User, Shield, Bell, Palette, Monitor, Lock, Save, CheckCircle2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Switch } from '@/components/ui/Switch';
import { updateUser, changePassword, setupMFA, verifyMFA, disableMFA } from '@/api/users';
import { toast } from 'sonner';

type SettingsTab = 'profile' | 'appearance' | 'notifications' | 'security';

const SettingsContent: React.FC = () => {
  const { user, updateUser: updateUserLocal } = useAuthStore();
  const [activeTab, setActiveTab] = useState<SettingsTab>('profile');
  const { darkMode, toggleDarkMode, color: selectedColor, previewColor, saveAppearance } = usePreferencesStore();
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const [mfaSetupData, setMfaSetupData] = useState<{ secret: string; qr_code: string } | null>(null);
  const [mfaToken, setMfaToken] = useState('');
  const [isSettingUpMfa, setIsSettingUpMfa] = useState(false);
  const [isMfaLoading, setIsMfaLoading] = useState(false);
  const [showDisableMfa, setShowDisableMfa] = useState(false);
  const [mfaDisableToken, setMfaDisableToken] = useState('');

  const mfaGeneration = useRef(0);
  const clearMfaSetup = () => {
    mfaGeneration.current += 1;
    setMfaSetupData(null);
    setIsSettingUpMfa(false);
    setMfaToken('');
    setMfaDisableToken('');
    setIsMfaLoading(false);
  };
  useEffect(() => () => { mfaGeneration.current += 1; }, []);

  const handleInitiateMFASetup = async () => {
    const generation = ++mfaGeneration.current;
    setIsMfaLoading(true);
    try {
      const data = await setupMFA();
      if (generation !== mfaGeneration.current) return;
      setMfaSetupData(data);
      setIsSettingUpMfa(true);
      setMfaToken('');
    } catch (error: any) {
      if (generation !== mfaGeneration.current) return;
      const errMsg = error.response?.data?.error || "Erreur lors de l'initialisation du 2FA";
      toast.error(errMsg);
    } finally {
      if (generation === mfaGeneration.current) setIsMfaLoading(false);
    }
  };

  const handleVerifyMFASetup = async () => {
    if (!mfaToken || mfaToken.length !== 6) {
      toast.error('Veuillez entrer un code à 6 chiffres');
      return;
    }
    const generation = mfaGeneration.current;
    setIsMfaLoading(true);
    try {
      await verifyMFA(mfaToken);
      if (generation !== mfaGeneration.current) return;
      clearMfaSetup();
      toast.success('Validation à deux facteurs (2FA) activée avec succès !');
      if (user) {
        updateUserLocal({ ...user, mfa_enabled: true });
      }
    } catch (error: any) {
      if (generation !== mfaGeneration.current) return;
      const errMsg = error.response?.data?.token || error.response?.data?.error || "Code invalide. Veuillez réessayer.";
      toast.error(errMsg);
    } finally {
      if (generation === mfaGeneration.current) setIsMfaLoading(false);
    }
  };

  const handleDisableMFA = async () => {
    if (!mfaDisableToken || mfaDisableToken.length !== 6) {
      toast.error('Veuillez entrer un code à 6 chiffres');
      return;
    }
    setIsMfaLoading(true);
    try {
      await disableMFA(mfaDisableToken);
      toast.success('Validation à deux facteurs (2FA) désactivée.');
      if (user) {
        updateUserLocal({ ...user, mfa_enabled: false });
      }
      setShowDisableMfa(false);
      setMfaDisableToken('');
    } catch (error: any) {
      const errMsg = error.response?.data?.token || error.response?.data?.error || "Code de validation invalide.";
      toast.error(errMsg);
    } finally {
      setIsMfaLoading(false);
    }
  };

  const [profileForm, setProfileForm] = useState({
    nom: user?.nom || '',
    prenom: user?.prenom || '',
    email: user?.email || '',
  });

  const [notifSettings, setNotifSettings] = useState({
    emailNotifications: user?.email_notifications ?? true,
    warrantyAlerts: user?.warranty_alerts ?? true,
    licenceAlerts: user?.licence_alerts ?? true,
    auditAlerts: user?.audit_alerts ?? false,
  });

  const [passwordForm, setPasswordForm] = useState({
    old_password: '',
    new_password: '',
    confirm_password: '',
  });

  const handleSave = async () => {
    if (!user?.id) return;

    setSaving(true);
    setSaved(false);
    try {
      if (activeTab === 'appearance') {
        saveAppearance();
        setSaved(true);
        toast.success('Apparence enregistrée');
        return;
      }
      // Update profile and notification settings on backend
      const updatedUser = await updateUser(user.id.toString(), {
        nom: profileForm.nom,
        prenom: profileForm.prenom,
        email_notifications: notifSettings.emailNotifications,
        warranty_alerts: notifSettings.warrantyAlerts,
        licence_alerts: notifSettings.licenceAlerts,
        audit_alerts: notifSettings.auditAlerts,
      });

      // Update local auth store
      updateUserLocal(updatedUser);

      setSaved(true);
      toast.success('Paramètres mis à jour avec succès');
      setTimeout(() => setSaved(false), 2000);
    } catch (error) {
      console.error('Error updating settings:', error);
      toast.error('Erreur lors de la mise à jour des paramètres');
    } finally {
      setSaving(false);
    }
  };

  const handlePasswordChange = async () => {
    try {
      await changePassword(passwordForm);
      toast.success('Mot de passe changé avec succès');
      setPasswordForm({ old_password: '', new_password: '', confirm_password: '' });
    } catch (error: any) {
      console.error('Error changing password:', error);
      const errorMessage = error.response?.data?.error || "Erreur lors du changement de mot de passe";
      toast.error(errorMessage);
    }
  };

  const tabs: { key: SettingsTab; label: string; icon: typeof Settings }[] = [
    { key: 'profile', label: 'Profil', icon: User },
    { key: 'appearance', label: 'Apparence', icon: Palette },
    { key: 'notifications', label: 'Notifications', icon: Bell },
    { key: 'security', label: 'Sécurité', icon: Shield },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="space-y-1.5">
        <div className="flex items-center space-x-3">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-gray-700 to-gray-900 flex items-center justify-center shadow-lg shadow-gray-900/20">
            <Settings size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Paramètres</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">Configurez votre profil et les préférences de l'application.</p>
          </div>
        </div>
      </div>

      <div className="flex flex-col lg:flex-row gap-6">
        {/* Sidebar Tabs */}
        <div className="lg:w-56 shrink-0">
          <nav className="flex lg:flex-col gap-1 overflow-x-auto lg:overflow-visible pb-2 lg:pb-0">
            {tabs.map(tab => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.key}
                  onClick={() => {
                    setActiveTab(tab.key);
                    if (tab.key !== 'security') {
                      clearMfaSetup();
                    }
                  }}
                  className={cn(
                    "flex items-center space-x-2.5 px-3 py-2.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap",
                    activeTab === tab.key
                      ? "bg-gray-900 dark:bg-orange-500 text-white shadow-sm"
                      : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white"
                  )}
                >
                  <Icon size={16} />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="bg-white dark:bg-gray-900 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
            {/* Profile Tab */}
            {activeTab === 'profile' && (
              <div className="p-6 space-y-6">
                <div>
                  <h2 className="text-lg font-bold text-gray-900 dark:text-white">Informations du Profil</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">Mettez à jour vos informations personnelles.</p>
                </div>

                <div className="flex items-center space-x-4 p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                  <div className="h-16 w-16 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white text-xl font-bold shadow-lg">
                    {user?.prenom?.[0]}{user?.nom?.[0]}
                  </div>
                  <div>
                    <p className="font-bold text-gray-900 dark:text-white">{user?.prenom} {user?.nom}</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">{user?.email}</p>
                    <p className="text-xs text-orange-600 font-semibold mt-0.5 capitalize">{user?.role?.replace('_', ' ')}</p>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Prénom</label>
                    <input
                      type="text"
                      className="form-input"
                      value={profileForm.prenom}
                      onChange={(e) => setProfileForm(prev => ({ ...prev, prenom: e.target.value }))}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Nom</label>
                    <input
                      type="text"
                      className="form-input"
                      value={profileForm.nom}
                      onChange={(e) => setProfileForm(prev => ({ ...prev, nom: e.target.value }))}
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Email</label>
                  <input
                    type="email"
                    className="form-input bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700"
                    value={profileForm.email}
                    disabled
                  />
                  <p className="text-[10px] text-gray-400 mt-1">L'email ne peut pas être modifié. Contactez un administrateur.</p>
                </div>
              </div>
            )}

            {/* Appearance Tab */}
            {activeTab === 'appearance' && (
              <div className="p-6 space-y-6">
                <div>
                  <h2 className="text-lg font-bold text-gray-900 dark:text-white">Apparence</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">Personnalisez l'interface de l'application.</p>
                </div>

                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      {darkMode ? <Moon size={20} className="text-indigo-400" /> : <Sun size={20} className="text-amber-500" />}
                      <div>
                        <p className="font-semibold text-sm text-gray-900 dark:text-white">Mode sombre</p>
                        <p className="text-xs text-gray-500 dark:text-gray-400">Basculer entre le thème clair et sombre</p>
                      </div>
                    </div>
                    <Switch 
                      aria-label="Mode sombre"
                      checked={darkMode} 
                      onChange={() => {
                        setSaved(false);
                        try { toggleDarkMode(); }
                        catch { toast.error('Impossible d’enregistrer le mode d’affichage.'); }
                      }}
                      onColor="bg-orange-500"
                    />
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      <Monitor size={20} className="text-blue-500" />
                      <div>
                        <p className="font-semibold text-sm text-gray-900 dark:text-white">Barre latérale compacte</p>
                        <p className="text-xs text-gray-500 dark:text-gray-400">Réduire la barre latérale pour plus d'espace</p>
                      </div>
                    </div>
                    <span className="text-xs text-gray-400 font-medium">Ctrl + B</span>
                  </div>

                  <div className="p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                    <div className="flex items-center space-x-3 mb-3">
                      <Palette size={20} className="text-violet-500" />
                      <div>
                        <p className="font-semibold text-sm text-gray-900 dark:text-white">Thème de couleur</p>
                        <p className="text-xs text-gray-500 dark:text-gray-400">{PALETTES.find(palette => palette.id === selectedColor)?.label}</p>
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      {PALETTES.map(palette => (
                        <button
                          type="button" key={palette.id} aria-label={palette.label}
                          aria-pressed={selectedColor === palette.id}
                          onClick={() => { previewColor(palette.id); setSaved(false); }}
                          className="h-8 w-8 rounded-lg border-2 border-white dark:border-gray-700 shadow-sm"
                          style={{ backgroundColor: palette.id, outline: selectedColor === palette.id ? '3px solid var(--accent-text)' : undefined }}
                        />
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Notifications Tab */}
            {activeTab === 'notifications' && (
              <div className="p-6 space-y-6">
                <div>
                  <h2 className="text-lg font-bold text-gray-900 dark:text-white">Notifications</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">Gérez vos préférences de notification.</p>
                </div>

                <div className="space-y-3">
                  {[
                    { key: 'emailNotifications', label: 'Notifications par email', desc: 'Recevoir des notifications par email' },
                    { key: 'warrantyAlerts', label: 'Alertes de garantie', desc: 'Être notifié des garanties expirant bientôt' },
                    { key: 'licenceAlerts', label: 'Alertes de licences', desc: 'Être notifié des licences expirant bientôt' },
                    { key: 'auditAlerts', label: 'Alertes d\'audit', desc: 'Recevoir les notifications d\'actions critiques' },
                  ].map(item => (
                    <div key={item.key} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                      <div>
                        <p className="font-semibold text-sm text-gray-900 dark:text-white">{item.label}</p>
                        <p className="text-xs text-gray-500 dark:text-gray-400">{item.desc}</p>
                      </div>
                      <Switch 
                        checked={notifSettings[item.key as keyof typeof notifSettings]} 
                        onChange={() => setNotifSettings(prev => ({
                          ...prev,
                          [item.key]: !prev[item.key as keyof typeof prev]
                        }))}
                        onColor="bg-orange-500"
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Security Tab */}
            {activeTab === 'security' && (
              <div className="p-6 space-y-6">
                <div>
                  <h2 className="text-lg font-bold text-gray-900 dark:text-white">Sécurité</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">Gérez la sécurité de votre compte.</p>
                </div>

                <div className="p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl space-y-4">
                  <div className="flex items-center space-x-3">
                    <Lock size={20} className="text-gray-600 dark:text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm text-gray-900 dark:text-white">Changer le mot de passe</p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">Min. 12 caractères, 1 majuscule, 1 chiffre, 1 caractère spécial</p>
                    </div>
                  </div>
                  <div className="space-y-3">
                    <input
                      type="password"
                      className="form-input"
                      placeholder="Mot de passe actuel"
                      value={passwordForm.old_password}
                      onChange={(e) => setPasswordForm(prev => ({ ...prev, old_password: e.target.value }))}
                    />
                    <input
                      type="password"
                      className="form-input"
                      placeholder="Nouveau mot de passe"
                      value={passwordForm.new_password}
                      onChange={(e) => setPasswordForm(prev => ({ ...prev, new_password: e.target.value }))}
                    />
                    <input
                      type="password"
                      className="form-input"
                      placeholder="Confirmer le nouveau mot de passe"
                      value={passwordForm.confirm_password}
                      onChange={(e) => setPasswordForm(prev => ({ ...prev, confirm_password: e.target.value }))}
                    />
                  </div>
                  <button
                    onClick={handlePasswordChange}
                    className="w-full bg-gray-900 dark:bg-orange-500 text-white dark:text-gray-900 px-4 py-2 rounded-lg text-sm font-semibold hover:bg-gray-800 dark:hover:bg-orange-600 transition-colors cursor-pointer"
                  >
                    Changer le mot de passe
                  </button>
                </div>

                 <div className="p-5 bg-gray-50 dark:bg-gray-800/50 rounded-xl space-y-4 border border-gray-100 dark:border-gray-800">
                  <div className="flex items-start space-x-3">
                    <Shield className="text-orange-500 mt-0.5 shrink-0" size={20} />
                    <div className="flex-1">
                      <p className="font-semibold text-sm text-gray-900 dark:text-white">Authentification à deux facteurs (2FA)</p>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                        Ajoutez une couche de sécurité supplémentaire à votre compte administrateur.
                      </p>
                    </div>
                    {user?.mfa_enabled && (
                      <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                        Activé
                      </span>
                    )}
                  </div>

                  {/* If user is not admin */}
                  {!(user?.role === 'super_admin' || user?.role === 'it_admin') ? (
                    <p className="text-xs text-amber-600 dark:text-amber-500 bg-amber-50 dark:bg-amber-950/20 p-2.5 rounded-lg">
                      Le 2FA est disponible uniquement pour les comptes d'administrateurs.
                    </p>
                  ) : (
                    <div className="pt-2">
                      {/* Active state */}
                      {user?.mfa_enabled ? (
                        <div className="space-y-3">
                          {!showDisableMfa ? (
                            <button
                              onClick={() => setShowDisableMfa(true)}
                              className="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg text-xs font-semibold transition-colors cursor-pointer"
                            >
                              Désactiver le 2FA
                            </button>
                          ) : (
                            <div className="space-y-3 bg-white dark:bg-gray-950 p-4 rounded-lg border border-red-100 dark:border-red-950/50">
                              <p className="text-xs font-medium text-gray-700 dark:text-gray-300">
                                Pour désactiver le 2FA, veuillez saisir le code de validation à 6 chiffres depuis votre application :
                              </p>
                              <div className="flex gap-2 max-w-xs">
                                <input
                                  type="text"
                                  maxLength={6}
                                  placeholder="000000"
                                  className="form-input text-center font-mono tracking-widest"
                                  value={mfaDisableToken}
                                  onChange={(e) => setMfaDisableToken(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                />
                                <button
                                  onClick={handleDisableMFA}
                                  disabled={isMfaLoading}
                                  className="px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-gray-400 text-white rounded-lg text-xs font-semibold whitespace-nowrap transition-colors cursor-pointer"
                                >
                                  {isMfaLoading ? 'Désactivation...' : 'Confirmer'}
                                </button>
                                <button
                                  onClick={() => {
                                    setShowDisableMfa(false);
                                    setMfaDisableToken('');
                                  }}
                                  className="px-3 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded-lg text-xs font-semibold hover:bg-gray-200 transition-colors cursor-pointer"
                                >
                                  Annuler
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      ) : (
                        /* Disabled state */
                        <div className="space-y-4">
                          {!isSettingUpMfa ? (
                            <button
                              onClick={handleInitiateMFASetup}
                              disabled={isMfaLoading}
                              className="px-4 py-2 bg-gray-900 dark:bg-orange-500 hover:bg-gray-800 dark:hover:bg-orange-600 text-white dark:text-gray-900 rounded-lg text-xs font-semibold transition-colors cursor-pointer"
                            >
                              {isMfaLoading ? 'Génération...' : 'Configurer le 2FA'}
                            </button>
                          ) : (
                            mfaSetupData && (
                              <div className="bg-white dark:bg-gray-950 p-4 rounded-lg border border-gray-150 dark:border-gray-800 space-y-4">
                                <div className="space-y-1">
                                  <h4 className="text-xs font-bold text-gray-900 dark:text-white">Étape 1 : Scannez le code QR</h4>
                                  <p className="text-[11px] text-gray-500 dark:text-gray-400">
                                    Scannez ce QR Code avec votre application d'authentification (Google Authenticator, Microsoft Authenticator, Duo, etc.).
                                  </p>
                                </div>

                                <div className="flex flex-col sm:flex-row items-center gap-4 bg-gray-50 dark:bg-gray-900/50 p-3 rounded-lg border border-gray-100 dark:border-gray-850">
                                  <div className="bg-white p-2 rounded-lg border border-gray-200">
                                    <img
                                      src={mfaSetupData.qr_code}
                                      alt="MFA QR Code"
                                      className="h-32 w-32 object-contain"
                                    />
                                  </div>
                                  <div className="space-y-1 text-center sm:text-left">
                                    <p className="text-xs font-semibold text-gray-700 dark:text-gray-300">Configuration manuelle :</p>
                                    <code className="block bg-gray-100 dark:bg-gray-800 px-2 py-1.5 rounded text-xs text-orange-600 dark:text-orange-400 font-mono select-all">
                                      {mfaSetupData.secret}
                                    </code>
                                  </div>
                                </div>

                                <div className="space-y-2">
                                  <h4 className="text-xs font-bold text-gray-900 dark:text-white">Étape 2 : Saisissez le code de validation</h4>
                                  <p className="text-[11px] text-gray-500 dark:text-gray-400">
                                    Saisissez le code à 6 chiffres affiché par l'application pour confirmer l'association.
                                  </p>
                                  <div className="flex gap-2 max-w-xs">
                                    <input
                                      type="text"
                                      maxLength={6}
                                      placeholder="000000"
                                      className="form-input text-center font-mono tracking-widest"
                                      value={mfaToken}
                                      onChange={(e) => setMfaToken(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                    />
                                    <button
                                      onClick={handleVerifyMFASetup}
                                      disabled={isMfaLoading}
                                      className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-semibold whitespace-nowrap transition-colors cursor-pointer"
                                    >
                                      {isMfaLoading ? 'Activation...' : 'Valider & Activer'}
                                    </button>
                                    <button
                                      onClick={() => {
                                        clearMfaSetup();
                                      }}
                                      className="px-3 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded-lg text-xs font-semibold hover:bg-gray-200 transition-colors cursor-pointer"
                                    >
                                      Annuler
                                    </button>
                                  </div>
                                </div>
                              </div>
                            )
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <div className="p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-xl">
                  <p className="text-sm font-semibold text-amber-800 dark:text-amber-500">Session active</p>
                  <p className="text-xs text-amber-600 dark:text-amber-600 mt-0.5">
                    Votre session expire après 30 minutes d'inactivité. Dernière connexion : {user?.last_login ? new Date(user.last_login).toLocaleString('fr-FR') : 'N/A'}
                  </p>
                </div>
              </div>
            )}

            {activeTab === 'security' && isMfaLoading && !isSettingUpMfa &&
              <button type="button" onClick={clearMfaSetup}>Annuler la configuration</button>}
            {/* Save Button */}
            <div className="p-4 border-t border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 flex justify-end">
              <button
                disabled={saving}
                onClick={handleSave}
                className={cn(
                  "flex items-center space-x-2 px-5 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm",
                  saved
                    ? "bg-green-500 text-white"
                    : "bg-gray-900 dark:bg-orange-500 hover:bg-gray-800 dark:hover:bg-orange-600 text-white"
                )}
              >
                {saved ? (
                  <>
                    <CheckCircle2 size={16} />
                    <span>Enregistré !</span>
                  </>
                ) : (
                  <>
                    <Save size={16} />
                    <span>Enregistrer</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const SettingsPage: React.FC = () => {
  const { user } = useAuthStore();
  // Account changes discard all form and enrollment state, including pending responses.
  return <SettingsContent key={user?.id ?? 'anonymous'} />;
};

export default SettingsPage;
