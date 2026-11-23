package com.example.materialcompare.domain;

import jakarta.persistence.*;
import java.math.BigDecimal;

@Entity
@Table(name = "materials")
public class Material {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 200)
    private String name;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "manufacturer_id")
    private Manufacturer manufacturer;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "category_id")
    private Category category;

    /** 参考単価（円） */
    @Column(nullable = false)
    private Integer price;

    @Column(name = "thermal_conductivity", precision = 6, scale = 4)
    private BigDecimal thermalConductivity;

    @Column(name = "fire_resistance", length = 20)
    private String fireResistance;

    @Column(length = 1000)
    private String description;

    protected Material() {}

    public Material(String name, Manufacturer manufacturer, Category category, Integer price,
                    BigDecimal thermalConductivity, String fireResistance, String description) {
        this.name = name;
        this.manufacturer = manufacturer;
        this.category = category;
        this.price = price;
        this.thermalConductivity = thermalConductivity;
        this.fireResistance = fireResistance;
        this.description = description;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public Manufacturer getManufacturer() { return manufacturer; }
    public Category getCategory() { return category; }
    public Integer getPrice() { return price; }
    public BigDecimal getThermalConductivity() { return thermalConductivity; }
    public String getFireResistance() { return fireResistance; }
    public String getDescription() { return description; }
}
