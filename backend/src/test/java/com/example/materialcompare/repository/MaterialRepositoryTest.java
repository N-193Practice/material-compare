package com.example.materialcompare.repository;

import static com.example.materialcompare.repository.MaterialSpecifications.*;
import static org.assertj.core.api.Assertions.assertThat;

import com.example.materialcompare.domain.Material;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.data.domain.PageRequest;

/** Flyway の初期データ（V2__seed_data.sql）を使って検索条件を検証する */
@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE) // test用 application.yml の H2(MySQLモード) を使う
class MaterialRepositoryTest {

    @Autowired MaterialRepository repository;

    @Test
    void キーワードの部分一致で検索できる() {
        var result = repository.findAll(nameContains("せっこう"), PageRequest.of(0, 20));
        assertThat(result.getContent()).hasSize(3)
                .allSatisfy(m -> assertThat(m.getName()).contains("せっこう"));
    }

    @Test
    void 価格の範囲で絞り込める() {
        var result = repository.findAll(
                priceAtLeast(3000).and(priceAtMost(5000)), PageRequest.of(0, 20));
        assertThat(result.getContent()).extracting(Material::getPrice)
                .allSatisfy(p -> assertThat(p).isBetween(3000, 5000));
    }

    @Test
    void ワイルドカード文字はエスケープされ全件ヒットしない() {
        var result = repository.findAll(nameContains("%"), PageRequest.of(0, 20));
        assertThat(result.getContent()).isEmpty();
    }
}
