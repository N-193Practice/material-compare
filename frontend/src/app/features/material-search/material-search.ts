import { CurrencyPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Material } from '../../core/models/material';
import { CompareStore, MAX_COMPARE } from '../../core/services/compare.store';
import { MaterialService } from '../../core/services/material.service';

@Component({
  selector: 'app-material-search',
  imports: [ReactiveFormsModule, CurrencyPipe, RouterLink],
  templateUrl: './material-search.html',
  styleUrl: './material-search.scss',
})
export class MaterialSearch {
  private readonly materialService = inject(MaterialService);
  private readonly fb = inject(NonNullableFormBuilder);
  protected readonly compare = inject(CompareStore);
  protected readonly maxCompare = MAX_COMPARE;

  protected readonly results = signal<Material[]>([]);
  protected readonly total = signal(0);
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly searched = signal(false);
  protected readonly apiStopped = signal(false);

  protected readonly form = this.fb.group({
    keyword: ['', [Validators.maxLength(50)]],
    minPrice: this.fb.control<number | null>(null, [Validators.min(0)]),
    maxPrice: this.fb.control<number | null>(null, [Validators.min(0)]),
  });

  protected search(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    this.loading.set(true);
    this.error.set(null);
    this.apiStopped.set(false);

    this.materialService.search({ ...this.form.getRawValue(), page: 0, size: 20 }).subscribe({
      next: (page) => {
        this.results.set(page.content);
        this.total.set(page.totalElements);
        this.searched.set(true);
        this.loading.set(false);
      },
      error: (err: unknown) => {
        // サーバーのエラー詳細は画面に出さない（情報漏えい対策）
        this.apiStopped.set(isApiStopped(err));
        this.error.set(
          this.apiStopped()
            ? 'デモ環境のAPIは現在停止中です（コスト削減のため必要な時だけ起動しています）。'
            : '検索に失敗しました。時間をおいて再度お試しください。',
        );
        this.loading.set(false);
      },
    });
  }

  protected addToCompare(material: Material): void {
    this.compare.add(material);
  }
}

/** EC2 停止中は CloudFront が 502/503/504 を返す */
function isApiStopped(err: unknown): boolean {
  return err instanceof HttpErrorResponse && [502, 503, 504].includes(err.status);
}
