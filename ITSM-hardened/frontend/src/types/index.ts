export type UserRole = 'super_admin' | 'it_admin' | 'it_operator' | 'service_manager' | 'auditor' | 'employee';

export interface Direction {
  id: string;
  nom: string;
  responsable?: string;
  created_at: string;
}

export interface User {
  id: string;
  email: string;
  nom: string;
  prenom: string;
  role: UserRole;
  direction?: string;
  direction_detail?: Direction;
  is_active: boolean;
  last_login?: string;
  created_at: string;
  email_notifications?: boolean;
  warranty_alerts?: boolean;
  licence_alerts?: boolean;
  audit_alerts?: boolean;
  mfa_enabled?: boolean;
}

export interface Fournisseur {
  id: string;
  nom: string;
  contact?: string;
  email?: string;
  telephone?: string;
  adresse?: string;
  created_at: string;
}

export type ActifType = 'PC' | 'serveur' | 'imprimante' | 'scanner' | 'routeur' | 'switch' | 'autre';
export type ActifStatut = 'en_stock' | 'attribue' | 'en_panne' | 'en_reparation' | 'hors_service' | 'reforme' | 'perdu' | 'vole';

export interface Actif {
  id: string;
  asset_tag?: string;
  designation?: string;
  type: ActifType;
  type_display: string;
  marque: string;
  modele: string;
  numero_serie: string;
  numero_inventaire?: string;
  statut: ActifStatut;
  statut_display: string;
  date_achat: string;
  fin_garantie: string;
  localisation?: string;
  direction: string;
  direction_detail?: Direction;
  affectation_1?: string;
  affectation_2?: string;
  affectation_3?: string;
  entite?: string;
  origine?: string;
  fournisseur?: string;
  fournisseur_detail?: Fournisseur;
  marche_bc?: string;
  notes?: string;
  created_by?: string;
  created_by_detail?: User;
  created_at: string;
  updated_at: string;
}

export interface Attribution {
  id: string;
  actif: string;
  actif_detail?: Actif;
  user: string;
  user_detail?: User;
  date_debut: string;
  date_fin?: string;
  notes?: string;
  created_by?: string;
  created_by_detail?: User;
  created_at: string;
}

export interface Licence {
  id: string;
  nom_logiciel: string;
  editeur: string;
  nb_postes: number;
  date_expiration: string;
  cle_licence: string;
  actif?: string;
  actif_detail?: Actif;
  created_at: string;
}

export interface AuditLog {
  id: string;
  user?: string;
  user_detail?: User;
  user_email?: string;
  action: string;
  entity: string;
  entity_id: string;
  old_state?: Record<string, any>;
  new_state?: Record<string, any>;
  ip_address?: string;
  user_agent?: string;
  created_at: string;
}

export interface DashboardKPIs {
  total_assets: number;
  in_stock: number;
  assigned: number;
  faulty: number;
  reformed: number;
  expiring_warranty: number;
  expiring_licenses: number;
}

export interface DashboardStats {
  kpis: DashboardKPIs;
  acquisitions_trend: Array<{ month: string; count: number }>;
  os_distribution: Array<{ os: string; count: number }>;
}

export interface ParcParType {
  type: ActifType;
  label: string;
  count: number;
}

export interface ParcParDirection {
  direction: string;
  count: number;
}

export interface WarrantyAlert {
  id: string;
  type: string;
  marque: string;
  modele: string;
  numero_serie: string;
  fin_garantie: string;
  jours_restants: number;
}

export interface LicenseAlert {
  id: string;
  nom_logiciel: string;
  editeur: string;
  date_expiration: string;
  jours_restants: number;
  cle_licence?: string;
  actif_associe?: string;
}

export interface ExpirationsResponse {
  garanties_expirees: WarrantyAlert[];
  licences_expirees: LicenseAlert[];
}
