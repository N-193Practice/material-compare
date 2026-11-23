import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { Material, MaterialSearchCondition, Page } from '../models/material';

@Injectable({ providedIn: 'root' })
export class MaterialService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/materials';

  search(condition: MaterialSearchCondition): Observable<Page<Material>> {
    let params = new HttpParams();
    // 空の条件はクエリに含めない（API側のバリデーションを素直に通すため）
    for (const [key, value] of Object.entries(condition)) {
      if (value !== null && value !== undefined && value !== '') {
        params = params.set(key, String(value));
      }
    }
    return this.http.get<Page<Material>>(this.baseUrl, { params });
  }

  findById(id: number): Observable<Material> {
    return this.http.get<Material>(`${this.baseUrl}/${id}`);
  }
}
