import { z } from 'zod';

export const LoginSchema = z.object({
  email: z.string().email("Format d'adresse email invalide").min(1, "L'adresse email est requise").max(254, "L'adresse email est trop longue"),
  password: z.string().min(8, "Le mot de passe doit faire au moins 8 caractères").max(128, "Le mot de passe est trop long"),
});

export const ActifSchema = z.object({
  type: z.enum(['PC', 'serveur', 'imprimante', 'scanner', 'routeur', 'switch', 'autre'], {
    message: "Le type d'actif est requis",
  }),
  marque: z.string().min(1, "La marque est requise").max(100, "La marque est trop longue"),
  modele: z.string().min(1, "Le modèle est requis").max(100, "Le modèle est trop long"),
  numero_serie: z.string().min(1, "Le numéro de série est requis").max(100, "Le numéro de série est trop long"),
  date_achat: z.string().min(1, "La date d'achat est requise"),
  fin_garantie: z.string().min(1, "La date de fin de garantie est requise"),
  localisation: z.string().max(200, "L'emplacement est trop long").optional(),
  direction: z.string().min(1, "La direction est requise"),
  numero_inventaire: z.string().max(50, "Le numéro d'inventaire est trop long").optional(),
  affectation_1: z.string().max(100, "L'affectation 1 est trop longue").optional(),
  affectation_2: z.string().max(100, "L'affectation 2 est trop longue").optional(),
  affectation_3: z.string().max(100, "L'affectation 3 est trop longue").optional(),
  entite: z.string().max(100, "L'entité est trop longue").optional(),
  origine: z.string().max(50, "L'origine est trop longue").optional(),
  fournisseur: z.string().max(100, "Le fournisseur est trop long").optional(),
  marche_bc: z.string().max(50, "Le marché/BC est trop long").optional(),
  notes: z.string().max(1000, "Les notes sont trop longues").optional(),
}).refine((data) => {
  if (data.date_achat && data.fin_garantie) {
    return new Date(data.date_achat) <= new Date(data.fin_garantie);
  }
  return true;
}, {
  message: "La date de fin de garantie ne peut pas être antérieure à la date d'achat",
  path: ["fin_garantie"],
});

export const AttributionSchema = z.object({
  actif: z.string().min(1, "L'actif est requis"),
  user: z.string().min(1, "Le bénéficiaire est requis"),
  date_debut: z.string().min(1, "La date de début est requise"),
  date_fin: z.string().optional().nullable(),
  notes: z.string().max(1000, "Les notes sont trop longues").optional(),
}).refine((data) => {
  if (data.date_debut && data.date_fin) {
    return new Date(data.date_debut) <= new Date(data.date_fin);
  }
  return true;
}, {
  message: "La date de fin ne peut pas être antérieure à la date de début",
  path: ["date_fin"],
});

export const LicenceSchema = z.object({
  nom_logiciel: z.string().min(1, "Le nom du logiciel est requis").max(100, "Le nom du logiciel est trop long"),
  editeur: z.string().min(1, "L'éditeur est requis").max(100, "L'éditeur est trop long"),
  nb_postes: z.number().int().positive("Le nombre de postes doit être positif").max(10000, "Le nombre de postes est trop élevé"),
  date_expiration: z.string().min(1, "La date d'expiration est requise"),
  cle_licence: z.string().min(1, "La clé de licence est requise").max(500, "La clé de licence est trop longue"),
  actif: z.string().optional().nullable(),
});
