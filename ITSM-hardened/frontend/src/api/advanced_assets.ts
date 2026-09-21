import api from './axios';

export interface StockTypeStat {
  type: string;
  count: number;
}

export interface StockDirectionStat {
  direction: string;
  count: number;
}

export interface StockStatusStat {
  statut: string;
  count: number;
}

export interface StockSituationResponse {
  stock_table: StockTableRow[];
  by_status: StockStatusStat[];
}

export interface StockTableRow {
  type: string;
  en_stock: number;
  sortie: number;
  total: number;
}

export interface ContratAlert {
  id: string;
  numero_contrat: string;
  fournisseur_nom: string;
  date_fin: string;
  type_contrat: string;
  days_left: number;
}

export const getStockSituation = async () => {
  const response = await api.get<StockSituationResponse>('assets/advanced/stock-situation/');
  return response.data;
};

export const getStockSituationTable = async () => {
  const response = await api.get<StockTableRow[]>('assets/advanced/stock-situation/?format=table');
  return response.data;
};

export const exportStockSituationExcel = async () => {
  const response = await api.get('assets/advanced/stock-situation/?export=xlsx', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportStockSituationPdf = async () => {
  const response = await api.get('assets/advanced/stock-situation/?export=pdf', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportPrintersExcel = async (statut?: string) => {
  const params = statut ? `?export=xlsx&statut=${statut}` : '?export=xlsx';
  const response = await api.get(`assets/advanced/printers/${params}`, {
    responseType: 'blob'
  });
  return response.data;
};

export const exportPrintersPdf = async (statut?: string) => {
  const params = statut ? `?export=pdf&statut=${statut}` : '?export=pdf';
  const response = await api.get(`assets/advanced/printers/${params}`, {
    responseType: 'blob'
  });
  return response.data;
};

export const exportEquipmentAgeExcel = async () => {
  const response = await api.get('assets/advanced/equipment-age/?export=xlsx', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportEquipmentAgePdf = async () => {
  const response = await api.get('assets/advanced/equipment-age/?export=pdf', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportArchiveExcel = async (statut?: string) => {
  const params = statut ? `?export=xlsx&statut=${statut}` : '?export=xlsx';
  const response = await api.get(`assets/advanced/archive/${params}`, {
    responseType: 'blob'
  });
  return response.data;
};

export const exportArchivePdf = async (statut?: string) => {
  const params = statut ? `?export=pdf&statut=${statut}` : '?export=pdf';
  const response = await api.get(`assets/advanced/archive/${params}`, {
    responseType: 'blob'
  });
  return response.data;
};

export const exportReformeExcel = async () => {
  const response = await api.get('assets/advanced/reforme/?export=xlsx', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportReformePdf = async () => {
  const response = await api.get('assets/advanced/reforme/?export=pdf', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportPVGarantieExcel = async () => {
  const response = await api.get('assets/advanced/pv-garantie/?export=xlsx', {
    responseType: 'blob'
  });
  return response.data;
};

export const exportPVGarantiePdf = async () => {
  const response = await api.get('assets/advanced/pv-garantie/?export=pdf', {
    responseType: 'blob'
  });
  return response.data;
};

export const getContratAlerts = async () => {
  const response = await api.get<ContratAlert[]>('assets/advanced/contrat-alerts/');
  return response.data;
};
