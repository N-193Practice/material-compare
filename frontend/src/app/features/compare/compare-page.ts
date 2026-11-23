import { CurrencyPipe } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { CompareStore } from '../../core/services/compare.store';

/**
 * TODO(11/23): 最も安い・最も断熱性能が高い値のハイライト
 */
@Component({
  selector: 'app-compare-page',
  imports: [CurrencyPipe, RouterLink],
  template: `
    <h1 class="page-title">建材を比較</h1>
    <p class="page-lead">選んだ建材の性能と価格を並べて確認できます。</p>

    @if (store.count() === 0) {
      <div class="panel empty">
        <p>比較リストは空です</p>
        <a routerLink="/" class="btn btn-primary">建材を探す</a>
      </div>
    } @else {
      <div class="panel table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col" class="label-col">項目</th>
              @for (m of store.items(); track m.id) {
                <th scope="col">
                  <span class="chip">{{ m.categoryName }}</span>
                  <span class="name">{{ m.name }}</span>
                  <button type="button" class="remove" (click)="store.remove(m.id)" [attr.aria-label]="m.name + 'を外す'">× 外す</button>
                </th>
              }
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">メーカー</th>
              @for (m of store.items(); track m.id) { <td>{{ m.manufacturerName }}</td> }
            </tr>
            <tr>
              <th scope="row">参考単価</th>
              @for (m of store.items(); track m.id) { <td class="num">{{ m.price | currency: 'JPY' }}</td> }
            </tr>
            <tr>
              <th scope="row">熱伝導率 W/(m・K)</th>
              @for (m of store.items(); track m.id) { <td class="num">{{ m.thermalConductivity ?? '-' }}</td> }
            </tr>
            <tr>
              <th scope="row">耐火性能</th>
              @for (m of store.items(); track m.id) { <td>{{ m.fireResistance ?? '-' }}</td> }
            </tr>
          </tbody>
        </table>
      </div>
      <p class="back"><a routerLink="/">← 検索に戻る</a></p>
    }
  `,
  styles: `
    .table-wrap { overflow-x: auto; }
    table { border-collapse: collapse; width: 100%; }
    th, td { padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--color-border); vertical-align: top; }
    thead th { background: #eef4f6; }
    tbody th { width: 180px; color: var(--color-text-muted); font-weight: 600; font-size: 0.85rem; background: #faf9f6; }
    .name { display: block; margin: 6px 0; font-size: 0.95rem; }
    .num { font-variant-numeric: tabular-nums; font-weight: 600; }
    .remove { border: none; background: none; color: var(--color-text-muted); cursor: pointer; padding: 0; font: inherit; font-size: 0.8rem; }
    .remove:hover { color: var(--color-error); }
    .empty { padding: 48px; text-align: center; }
    .back { margin-top: 16px; }
  `,
})
export class ComparePage {
  protected readonly store = inject(CompareStore);
}
