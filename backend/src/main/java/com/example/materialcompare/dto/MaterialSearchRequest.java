package com.example.materialcompare.dto;

import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;

/** GET /api/materials のクエリパラメータ。フロントと同じルールをサーバーでも必ず検証する */
public record MaterialSearchRequest(
        @Size(max = 50) String keyword,
        Long categoryId,
        @Min(0) Integer minPrice,
        @Min(0) Integer maxPrice,
        @Min(0) Integer page,
        @Min(1) @Max(100) Integer size
) {
    public int pageOrDefault() { return page == null ? 0 : page; }
    public int sizeOrDefault() { return size == null ? 20 : size; }

    @AssertTrue(message = "minPrice must be less than or equal to maxPrice")
    public boolean isPriceRangeValid() {
        return minPrice == null || maxPrice == null || minPrice <= maxPrice;
    }
}
