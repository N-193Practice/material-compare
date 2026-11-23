package com.example.materialcompare.service;

import static com.example.materialcompare.repository.MaterialSpecifications.*;

import com.example.materialcompare.domain.Material;
import com.example.materialcompare.dto.MaterialResponse;
import com.example.materialcompare.dto.MaterialSearchRequest;
import com.example.materialcompare.dto.PageResponse;
import com.example.materialcompare.repository.MaterialRepository;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class MaterialService {

    private final MaterialRepository repository;

    public MaterialService(MaterialRepository repository) {
        this.repository = repository;
    }

    public PageResponse<MaterialResponse> search(MaterialSearchRequest req) {
        Specification<Material> spec = nameContains(req.keyword())
                .and(categoryIs(req.categoryId()))
                .and(priceAtLeast(req.minPrice()))
                .and(priceAtMost(req.maxPrice()));
        var pageable = PageRequest.of(req.pageOrDefault(), req.sizeOrDefault(), Sort.by("id"));
        return PageResponse.from(repository.findAll(spec, pageable).map(MaterialResponse::from));
    }

    public MaterialResponse findById(Long id) {
        return repository.findById(id)
                .map(MaterialResponse::from)
                .orElseThrow(() -> new MaterialNotFoundException(id));
    }
}
