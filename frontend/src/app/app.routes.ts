import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./features/material-search/material-search').then((m) => m.MaterialSearch),
  },
  {
    path: 'compare',
    loadComponent: () => import('./features/compare/compare-page').then((m) => m.ComparePage),
  },
  // TODO(11/23): login, favorites
  { path: '**', redirectTo: '' },
];
