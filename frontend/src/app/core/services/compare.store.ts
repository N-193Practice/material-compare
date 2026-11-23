import { Injectable, computed, signal } from '@angular/core';
import { Material } from '../models/material';

export const MAX_COMPARE = 3;

/**
 * 比較リストの状態管理（Signals）。
 * NgRx等を入れるほどの規模ではないため、サービス＋signalで十分と判断（docs/adr/0002 参照）。
 */
@Injectable({ providedIn: 'root' })
export class CompareStore {
  private readonly _items = signal<Material[]>([]);

  readonly items = this._items.asReadonly();
  readonly count = computed(() => this._items().length);
  readonly isFull = computed(() => this._items().length >= MAX_COMPARE);

  has(id: number): boolean {
    return this._items().some((m) => m.id === id);
  }

  /** 追加できたら true。上限超過・重複は false */
  add(material: Material): boolean {
    if (this.isFull() || this.has(material.id)) {
      return false;
    }
    this._items.update((items) => [...items, material]);
    return true;
  }

  remove(id: number): void {
    this._items.update((items) => items.filter((m) => m.id !== id));
  }

  clear(): void {
    this._items.set([]);
  }
}
