import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { MaterialService } from './material.service';

describe('MaterialService', () => {
  let service: MaterialService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(MaterialService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => httpMock.verify());

  it('空の条件はクエリパラメータに含めない', () => {
    service.search({ keyword: '断熱', minPrice: null, maxPrice: undefined, page: 0 }).subscribe();

    const req = httpMock.expectOne((r) => r.url === '/api/materials');
    expect(req.request.method).toBe('GET');
    expect(req.request.params.get('keyword')).toBe('断熱');
    expect(req.request.params.get('page')).toBe('0');
    expect(req.request.params.has('minPrice')).toBe(false);
    expect(req.request.params.has('maxPrice')).toBe(false);
    req.flush({ content: [], totalElements: 0, totalPages: 0, number: 0, size: 20 });
  });
});
