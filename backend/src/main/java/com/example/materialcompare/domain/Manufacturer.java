package com.example.materialcompare.domain;

import jakarta.persistence.*;

@Entity
@Table(name = "manufacturers")
public class Manufacturer {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    protected Manufacturer() {}

    public Manufacturer(String name) { this.name = name; }

    public Long getId() { return id; }
    public String getName() { return name; }
}
