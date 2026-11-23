package com.example.materialcompare.repository;

import com.example.materialcompare.domain.Material;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;

public interface MaterialRepository extends JpaRepository<Material, Long>, JpaSpecificationExecutor<Material> {

    /** 一覧でメーカー名・カテゴリ名を使うため、N+1 を避けて一緒に取得する */
    @Override
    @EntityGraph(attributePaths = {"manufacturer", "category"})
    Page<Material> findAll(Specification<Material> spec, Pageable pageable);
}
