package com.example.materialcompare.dto;

import com.example.materialcompare.domain.Material;
import java.math.BigDecimal;

/** エンティティをそのまま返さず、公開してよい項目だけを返す */
public record MaterialResponse(
        Long id,
        String name,
        String manufacturerName,
        String categoryName,
        Integer price,
        BigDecimal thermalConductivity,
        String fireResistance,
        String description
) {
    public static MaterialResponse from(Material m) {
        return new MaterialResponse(
                m.getId(), m.getName(),
                m.getManufacturer().getName(), m.getCategory().getName(),
                m.getPrice(), m.getThermalConductivity(), m.getFireResistance(), m.getDescription());
    }
}
