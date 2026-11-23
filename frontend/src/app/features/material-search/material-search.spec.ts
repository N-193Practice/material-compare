import { HttpErrorResponse } from '@angular/common/http';
import { provideRouter } from '@angular/router';
import { render, screen } from '@testing-library/angular';
import userEvent from '@testing-library/user-event';
import { of, throwError } from 'rxjs';
import { Material } from '../../core/models/material';
import { MaterialService } from '../../core/services/material.service';
import { MaterialSearch } from './material-search';

const materials: Material[] = [
  {
    id: 1,
    name: '高性能グラスウール16K',
    manufacturerName: 'メーカーA',
    categoryName: '断熱材',
    price: 3200,
    thermalConductivity: 0.038,
    fireResistance: '不燃',
    description: '',
  },
  {
    id: 2,
    name: '<script>alert(1)</script>',
    manufacturerName: 'メーカーB',
    categoryName: '断熱材',
    price: 4500,
    thermalConductivity: 0.024,
    fireResistance: null,
    description: '',
  },
];

async function setup(search = jest.fn().mockReturnValue(
  of({ content: materials, totalElements: 2, totalPages: 1, number: 0, size: 20 }),
)) {
  await render(MaterialSearch, {
    providers: [provideRouter([]), { provide: MaterialService, useValue: { search } }],
  });
  return { search, user: userEvent.setup() };
}

describe('MaterialSearch', () => {
  it('キーワードで検索すると結果が表示される', async () => {
    const { search, user } = await setup();

    await user.type(screen.getByLabelText('キーワード'), '断熱');
    await user.click(screen.getByRole('button', { name: '検索' }));

    expect(search).toHaveBeenCalledWith(expect.objectContaining({ keyword: '断熱' }));
    expect(await screen.findByText('高性能グラスウール16K')).toBeInTheDocument();
    expect(screen.getByText('2 件')).toBeInTheDocument();
  });

  it('建材名に含まれるHTMLはタグとして解釈されず文字列で表示される（XSS対策）', async () => {
    const { user } = await setup();
    await user.click(screen.getByRole('button', { name: '検索' }));

    expect(await screen.findByText('<script>alert(1)</script>')).toBeInTheDocument();
    expect(document.querySelector('.results script')).toBeNull();
  });

  it('比較に追加すると件数が増え、ボタンが「追加済み」になる', async () => {
    const { user } = await setup();
    await user.click(screen.getByRole('button', { name: '検索' }));

    const [firstAddButton] = await screen.findAllByRole('button', { name: '比較に追加' });
    await user.click(firstAddButton);

    expect(screen.getByText(/比較リスト: 1 \/ 3/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '追加済み' })).toBeDisabled();
  });

  it('負の価格を入力するとエラーを表示し、APIを呼ばない', async () => {
    const { search, user } = await setup();

    await user.type(screen.getByLabelText('価格（下限）'), '-1');
    await user.click(screen.getByRole('button', { name: '検索' }));

    expect(screen.getByText('価格は0以上で入力してください')).toBeInTheDocument();
    expect(search).not.toHaveBeenCalled();
  });

  it('APIエラー時は汎用メッセージを表示する', async () => {
    const { user } = await setup(jest.fn().mockReturnValue(throwError(() => new Error('500'))));
    await user.click(screen.getByRole('button', { name: '検索' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('検索に失敗しました');
  });

  it('APIが停止中（502）の場合は停止中である旨を表示する', async () => {
    const { user } = await setup(
      jest.fn().mockReturnValue(throwError(() => new HttpErrorResponse({ status: 502 }))),
    );
    await user.click(screen.getByRole('button', { name: '検索' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('現在停止中です');
  });
});
