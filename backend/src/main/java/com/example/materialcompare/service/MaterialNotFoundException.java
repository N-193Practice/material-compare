package com.example.materialcompare.service;

public class MaterialNotFoundException extends RuntimeException {
    public MaterialNotFoundException(Long id) {
        super("Material not found: " + id);
    }
}
