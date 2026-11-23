package com.example.materialcompare.dto;

import java.util.List;
import org.springframework.data.domain.Page;

/** Page をそのまま JSON にすると形式が不安定なため、フロントの Page<T> 型と揃えた DTO で返す */
public record PageResponse<T>(List<T> content, long totalElements, int totalPages, int number, int size) {
    public static <T> PageResponse<T> from(Page<T> page) {
        return new PageResponse<>(page.getContent(), page.getTotalElements(),
                page.getTotalPages(), page.getNumber(), page.getSize());
    }
}
