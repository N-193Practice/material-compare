package com.example.materialcompare.repository;

import com.example.materialcompare.domain.Material;
import org.springframework.data.jpa.domain.Specification;

/**
 * 検索条件。値は全て JPA のバインドパラメータとして渡るため SQL インジェクションにならない。
 * Spring Data JPA 4 は null の Specification を許容しないため、条件なしの場合は常に真（conjunction）を返す。
 */
public final class MaterialSpecifications {

    private MaterialSpecifications() {}

    private static Specification<Material> always() {
        return (root, query, cb) -> cb.conjunction();
    }

    public static Specification<Material> nameContains(String keyword) {
        if (keyword == null || keyword.isBlank()) return always();
        String escaped = keyword.strip()
                .replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_");
        return (root, query, cb) -> cb.like(root.get("name"), "%" + escaped + "%", '\\');
    }

    public static Specification<Material> categoryIs(Long categoryId) {
        if (categoryId == null) return always();
        return (root, query, cb) -> cb.equal(root.get("category").get("id"), categoryId);
    }

    public static Specification<Material> priceAtLeast(Integer min) {
        if (min == null) return always();
        return (root, query, cb) -> cb.greaterThanOrEqualTo(root.get("price"), min);
    }

    public static Specification<Material> priceAtMost(Integer max) {
        if (max == null) return always();
        return (root, query, cb) -> cb.lessThanOrEqualTo(root.get("price"), max);
    }
}
