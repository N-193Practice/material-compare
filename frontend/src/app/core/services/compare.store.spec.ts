import { TestBed } from '@angular/core/testing';
import { Material } from '../models/material';
import { CompareStore, MAX_COMPARE } from './compare.store';

const material = (id: number): Material => ({
  id,
  name: `建材${id}`,
  manufacturerName: 'メーカーA',
  categoryName: '断熱材',
  price: 1000 * id,
  thermalConductivity: null,
  fireResistance: null,
  description: '',
});

describe('CompareStore', () => {
  let store: CompareStore;

  beforeEach(() => {
    store = TestBed.inject(CompareStore);
  });

  it('建材を追加できる', () => {
    expect(store.add(material(1))).toBe(true);
    expect(store.count()).toBe(1);
  });

  it('同じ建材は重複して追加できない', () => {
    store.add(material(1));
    expect(store.add(material(1))).toBe(false);
    expect(store.count()).toBe(1);
  });

  it(`${MAX_COMPARE}件を超えて追加できない`, () => {
    for (let i = 1; i <= MAX_COMPARE; i++) store.add(material(i));
    expect(store.isFull()).toBe(true);
    expect(store.add(material(99))).toBe(false);
    expect(store.count()).toBe(MAX_COMPARE);
  });

  it('削除すると件数が減る', () => {
    store.add(material(1));
    store.add(material(2));
    store.remove(1);
    expect(store.items().map((m) => m.id)).toEqual([2]);
  });
});
