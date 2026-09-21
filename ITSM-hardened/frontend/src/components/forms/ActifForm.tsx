import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ActifSchema } from '@/lib/validators';
import type { ActifType, Actif } from '@/types/index';
import { useDirections } from '@/hooks/useOrganizations';
import { useCreateAsset, useUpdateAsset } from '@/hooks/useAssets';
import { useNavigate } from 'react-router-dom';
import {
  ChevronRight,
  ChevronLeft,
  Check,
  Info,
  Calendar,
  MapPin,
  Building2,
  Package,
  ShoppingCart
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface ActifFormProps {
  initialData?: Partial<Actif>;
  onSuccess?: () => void;
  onCancel?: () => void;
  isEdit?: boolean;
}

// Sanitize input to prevent XSS
const sanitizeInput = (input: string): string => {
  return input
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');
};

type ActifFormValues = {
  type: ActifType;
  marque: string;
  modele: string;
  numero_serie: string;
  numero_inventaire?: string;
  date_achat: string;
  fin_garantie: string;
  localisation?: string;
  direction: string;
  affectation_1?: string;
  affectation_2?: string;
  affectation_3?: string;
  entite?: string;
  origine?: string;
  fournisseur?: string;
  marche_bc?: string;
  notes?: string;
};

const STEPS = [
  { id: 1, title: 'Identification', icon: Info },
  { id: 2, title: 'Dates & Lieu', icon: Calendar },
  { id: 3, title: 'Organisation', icon: Building2 },
  { id: 4, title: 'Achats', icon: ShoppingCart },
  { id: 5, title: 'Confirmation', icon: Check },
];

export const ActifForm: React.FC<ActifFormProps> = ({ initialData, onSuccess, onCancel, isEdit = false }) => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();
  const { data: directions } = useDirections();
  const createAsset = useCreateAsset();
  const updateAsset = useUpdateAsset();

  const {
    register,
    handleSubmit,
    trigger,
    watch,
    formState: { errors },
  } = useForm<ActifFormValues>({
    resolver: zodResolver(ActifSchema),
    defaultValues: isEdit && initialData ? {
      type: initialData.type || 'PC',
      marque: initialData.marque || '',
      modele: initialData.modele || '',
      numero_serie: initialData.numero_serie || '',
      numero_inventaire: initialData.numero_inventaire || '',
      date_achat: initialData.date_achat || '',
      fin_garantie: initialData.fin_garantie || '',
      localisation: initialData.localisation || '',
      direction: initialData.direction || '',
      affectation_1: initialData.affectation_1 || '',
      affectation_2: initialData.affectation_2 || '',
      affectation_3: initialData.affectation_3 || '',
      entite: initialData.entite || '',
      origine: initialData.origine || '',
      fournisseur: initialData.fournisseur || '',
      marche_bc: initialData.marche_bc || '',
      notes: initialData.notes || '',
    } : {
      type: 'PC',
    } as any
  });

  const formValues = watch();

  const nextStep = async () => {
    // Validate current step fields before proceeding
    let fieldsToValidate: (keyof ActifFormValues)[] = [];
    if (currentStep === 1) fieldsToValidate = ['type', 'marque', 'modele', 'numero_serie', 'numero_inventaire'];
    if (currentStep === 2) fieldsToValidate = ['date_achat', 'fin_garantie', 'localisation'];
    if (currentStep === 3) fieldsToValidate = ['direction', 'entite', 'affectation_1', 'affectation_2', 'affectation_3'];
    if (currentStep === 4) fieldsToValidate = ['origine', 'marche_bc', 'notes']; // Add fournisseur if populated

    const isValid = await trigger(fieldsToValidate);
    if (isValid) {
      setCurrentStep((prev) => Math.min(prev + 1, STEPS.length));
    }
  };

  const prevStep = () => {
    setCurrentStep((prev) => Math.max(prev - 1, 1));
  };

  const onSubmit = (data: ActifFormValues) => {
    // Sanitize all text fields before submission
    const sanitizedData = {
      ...data,
      marque: sanitizeInput(data.marque),
      modele: sanitizeInput(data.modele),
      numero_serie: sanitizeInput(data.numero_serie),
      numero_inventaire: data.numero_inventaire ? sanitizeInput(data.numero_inventaire) : undefined,
      localisation: data.localisation ? sanitizeInput(data.localisation) : undefined,
      affectation_1: data.affectation_1 ? sanitizeInput(data.affectation_1) : undefined,
      affectation_2: data.affectation_2 ? sanitizeInput(data.affectation_2) : undefined,
      affectation_3: data.affectation_3 ? sanitizeInput(data.affectation_3) : undefined,
      entite: data.entite ? sanitizeInput(data.entite) : undefined,
      origine: data.origine ? sanitizeInput(data.origine) : undefined,
      marche_bc: data.marche_bc ? sanitizeInput(data.marche_bc) : undefined,
      notes: data.notes ? sanitizeInput(data.notes) : undefined,
    };

    if (isEdit && initialData?.id) {
      updateAsset.mutate({ id: initialData.id, data: sanitizedData }, {
        onSuccess: () => {
          onSuccess?.();
        },
      });
    } else {
      createAsset.mutate(sanitizedData, {
        onSuccess: () => {
          if (onSuccess) {
            onSuccess();
          } else {
            navigate('/actifs');
          }
        },
      });
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header with cancel button for edit mode */}
      {isEdit && onCancel && (
        <div className="mb-4 flex justify-end">
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 text-sm font-semibold text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
          >
            Annuler
          </button>
        </div>
      )}

      {/* Progress Stepper */}
      <div className="mb-8 flex justify-between px-4">
        {STEPS.map((step, index) => {
          const StepIcon = step.icon;
          const isActive = currentStep === step.id;
          const isCompleted = currentStep > step.id;

          return (
            <div key={step.id} className="flex flex-col items-center relative z-10 flex-1">
              <div
                className={cn(
                  "h-10 w-10 rounded-full flex items-center justify-center transition-all duration-300",
                  isActive && "bg-orange-500 text-white shadow-lg ring-4 ring-orange-500/20 scale-110",
                  isCompleted && "bg-green-500 text-white",
                  !isActive && !isCompleted && "bg-gray-200 dark:bg-gray-900 text-gray-500 dark:text-gray-400"
                )}
              >
                {isCompleted ? <Check size={20} /> : <StepIcon size={20} />}
              </div>
              <span className={cn(
                "mt-2 text-[10px] font-bold uppercase tracking-wider text-center hidden sm:block",
                isActive ? "text-gray-900 dark:text-white" : "text-gray-500 dark:text-gray-400"
              )}>
                {step.title}
              </span>
              
              {/* Connector Line */}
              {index < STEPS.length - 1 && (
                <div className="absolute left-[50%] top-5 w-full h-0.5 bg-gray-200 dark:bg-gray-900 -z-10 hidden sm:block">
                  <div
                    className={cn(
                      "h-full bg-green-500 transition-all duration-500",
                      isCompleted ? "w-full" : "w-0"
                    )}
                  />
                </div>
              )}
            </div>
          );
        })}
      </div>

      <div className="p-8 min-h-[400px] flex flex-col bg-white dark:bg-gray-950 border border-gray-200 dark:border-gray-800 shadow-xl rounded-2xl">
        <form onSubmit={handleSubmit(onSubmit as any)} className="grow">
          
          {/* Step 1: Identification */}
          {currentStep === 1 && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400">
                  <Package size={24} />
                </div>
                <div>
                  <h2 className="text-lg font-bold">Identification de l'actif</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Informations de base et numéros de série.</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">Type d'actif</label>
                  <select {...register('type')} className="form-input">
                    <option value="PC">Ordinateur Portable</option>
                    <option value="serveur">Serveur</option>
                    <option value="imprimante">Imprimante</option>
                    <option value="scanner">Scanner</option>
                    <option value="routeur">Routeur</option>
                    <option value="autre">Autre</option>
                  </select>
                  {errors.type && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.type.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Marque</label>
                  <input 
                    type="text" 
                    placeholder="ex: HP, Dell, Apple..." 
                    className="form-input"
                    {...register('marque')} 
                  />
                  {errors.marque && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.marque.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Modèle</label>
                  <input 
                    type="text" 
                    placeholder="ex: EliteBook 840 G8" 
                    className="form-input"
                    {...register('modele')} 
                  />
                  {errors.modele && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.modele.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Numéro de Série (S/N)</label>
                  <input 
                    type="text" 
                    placeholder="S/N unique constructeur" 
                    className="form-input font-mono"
                    {...register('numero_serie')} 
                  />
                  {errors.numero_serie && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.numero_serie.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Numéro d'Inventaire (N° INV)</label>
                  <input 
                    type="text" 
                    placeholder="ex: INV-2026-001" 
                    className="form-input font-mono"
                    {...register('numero_inventaire')} 
                  />
                  {errors.numero_inventaire && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.numero_inventaire.message}</p>}
                </div>
              </div>
            </div>
          )}

          {/* Step 2: Dates & Localisation */}
          {currentStep === 2 && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400">
                  <Calendar size={24} />
                </div>
                <div>
                  <h2 className="text-lg font-bold">Cycle de vie & Localisation</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Dates de garantie et emplacement physique.</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Date d'acquisition</label>
                  <input 
                    type="date" 
                    className="form-input"
                    {...register('date_achat')} 
                  />
                  {errors.date_achat && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.date_achat.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Fin de garantie</label>
                  <input 
                    type="date" 
                    className="form-input"
                    {...register('fin_garantie')} 
                  />
                  {errors.fin_garantie && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.fin_garantie.message}</p>}
                </div>

                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium flex items-center">
                    <MapPin size={14} className="mr-1" />
                    Emplacement / Bureau / Local
                  </label>
                  <input 
                    type="text" 
                    placeholder="ex: Bureau 12, 2ème étage, Aile Nord" 
                    className="form-input"
                    {...register('localisation')} 
                  />
                  {errors.localisation && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.localisation.message}</p>}
                </div>
              </div>
            </div>
          )}

          {/* Step 3: Organisation */}
          {currentStep === 3 && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400">
                  <Building2 size={24} />
                </div>
                <div>
                  <h2 className="text-lg font-bold">Affectation Administrative</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Rattachement hiérarchique et organisationnel.</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">Direction propriétaire</label>
                  <select {...register('direction')} className="form-input">
                    <option value="">Sélectionner une direction...</option>
                    {Array.isArray((directions as any)?.results) ? (directions as any).results.map((dir: any) => (
                      <option key={dir.id} value={dir.id}>{dir.nom}</option>
                    )) : Array.isArray(directions) ? (directions as any).map((dir: any) => (
                      <option key={dir.id} value={dir.id}>{dir.nom}</option>
                    )) : null}
                  </select>
                  {errors.direction && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.direction.message}</p>}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Affectation 1 (ex: Pôle)</label>
                  <input 
                    type="text" 
                    placeholder="Niveau 1" 
                    className="form-input"
                    {...register('affectation_1')} 
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Affectation 2 (ex: Division)</label>
                  <input 
                    type="text" 
                    placeholder="Niveau 2" 
                    className="form-input"
                    {...register('affectation_2')} 
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Affectation 3 (ex: Service)</label>
                  <input 
                    type="text" 
                    placeholder="Niveau 3" 
                    className="form-input"
                    {...register('affectation_3')} 
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Entité</label>
                  <input 
                    type="text" 
                    placeholder="Entité légale ou financière" 
                    className="form-input"
                    {...register('entite')} 
                  />
                </div>
              </div>
            </div>
          )}

          {/* Step 4: Achats */}
          {currentStep === 4 && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400">
                  <ShoppingCart size={24} />
                </div>
                <div>
                  <h2 className="text-lg font-bold">Informations d'Achat</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Références du marché et fournisseur.</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Origine</label>
                  <select {...register('origine')} className="form-input">
                    <option value="">Sélectionner une origine...</option>
                    <option value="Achat">Achat / Marché Public</option>
                    <option value="Don">Don</option>
                    <option value="Transfert">Transfert inter-administration</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Marché / Bon de commande</label>
                  <input 
                    type="text" 
                    placeholder="ex: BC-1234/2026" 
                    className="form-input"
                    {...register('marche_bc')} 
                  />
                </div>

                {/* Optional: Add Fournisseur field here if needed. For now it's manual text entry or could be a select if we fetch them. */}
                {/* 
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">Société / Fournisseur</label>
                  <select {...register('fournisseur')} className="form-input">
                     <option value="">Sélectionner...</option>
                  </select>
                </div> 
                */}

                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">Notes & Observations (Flag)</label>
                  <textarea 
                    rows={4}
                    placeholder="Informations complémentaires, particularités..." 
                    className="form-input resize-none"
                    {...register('notes')} 
                  />
                  {errors.notes && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{errors.notes.message}</p>}
                </div>
              </div>
            </div>
          )}

          {/* Step 5: Confirmation */}
          {currentStep === 5 && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-2 rounded-lg bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400">
                  <Check size={24} />
                </div>
                <div>
                  <h2 className="text-lg font-bold">Récapitulatif ITAM</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Vérifiez les informations avant l'enregistrement.</p>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-y-4 gap-x-8 bg-gray-50 dark:bg-gray-800/50 p-6 rounded-xl border border-gray-200 dark:border-gray-800">
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">Type</span>
                  <span className="font-semibold">{formValues.type}</span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">S/N</span>
                  <span className="font-mono font-semibold">{formValues.numero_serie}</span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">N° INV</span>
                  <span className="font-mono font-semibold">{formValues.numero_inventaire || '---'}</span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">Matériel</span>
                  <span className="font-semibold">{formValues.marque} {formValues.modele}</span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">Direction</span>
                  <span className="font-semibold">
                    {Array.isArray((directions as any)?.results) 
                      ? (directions as any).results.find((d: any) => d.id === formValues.direction)?.nom 
                      : Array.isArray(directions) 
                        ? (directions as any).find((d: any) => d.id === formValues.direction)?.nom 
                        : '---'}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">Affectation 1</span>
                  <span className="font-semibold">{formValues.affectation_1 || '---'}</span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase font-bold text-gray-500 dark:text-gray-400 tracking-widest">Marché / BC</span>
                  <span className="font-semibold">{formValues.marche_bc || '---'}</span>
                </div>
              </div>

              <div className="p-4 bg-orange-50 dark:bg-orange-900/10 border border-orange-200 dark:border-orange-900/30 rounded-lg flex items-start space-x-3">
                <Info size={18} className="text-orange-600 dark:text-orange-400 shrink-0 mt-0.5" />
                <p className="text-xs text-orange-600 dark:text-orange-400">
                  Une fois enregistré, cet actif sera disponible dans l'inventaire avec le statut "En Stock". 
                  Toute modification sera tracée dans le journal d'audit.
                </p>
              </div>
            </div>
          )}

        </form>

        {/* Footer Actions */}
        <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-800 flex justify-between items-center">
          <button
            type="button"
            onClick={prevStep}
            className={cn(
              "flex items-center space-x-2 text-sm font-medium px-4 py-2 rounded-lg transition-colors",
              currentStep === 1 ? "invisible" : "text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-100 dark:hover:bg-gray-800"
            )}
          >
            <ChevronLeft size={18} />
            <span>Précédent</span>
          </button>

          {currentStep < STEPS.length ? (
            <button
              type="button"
              onClick={nextStep}
              className="flex items-center space-x-2 bg-gray-900 dark:bg-gray-100 text-white dark:text-gray-900 text-sm font-semibold px-6 py-2 rounded-lg hover:bg-gray-800 dark:hover:bg-white transition-colors shadow-sm"
            >
              <span>Suivant</span>
              <ChevronRight size={18} />
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSubmit(onSubmit)}
              disabled={createAsset.isPending}
              className="flex items-center space-x-2 bg-orange-500 hover:bg-orange-600 text-white text-sm font-bold px-8 py-2.5 rounded-lg transition-all shadow-md active:scale-95 disabled:opacity-50"
            >
              {createAsset.isPending ? (
                <div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
              ) : (
                <Check size={18} />
              )}
              <span>Enregistrer l'actif</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
