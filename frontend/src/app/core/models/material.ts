/** 建材（APIレスポンス: GET /api/materials） */
export interface Material {
  id: number;
  name: string;
  manufacturerName: string;
  categoryName: string;
  /** 参考単価（円） */
  price: number;
  /** 熱伝導率 W/(m・K)。断熱材などで比較に使う */
  thermalConductivity: number | null;
  fireResistance: string | null;
  description: string;
}

export interface Page<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  number: number;
  size: number;
}

export interface MaterialSearchCondition {
  keyword?: string;
  categoryId?: number | null;
  minPrice?: number | null;
  maxPrice?: number | null;
  page?: number;
  size?: number;
}
