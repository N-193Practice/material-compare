package com.example.materialcompare.web;

import com.example.materialcompare.dto.MaterialResponse;
import com.example.materialcompare.dto.MaterialSearchRequest;
import com.example.materialcompare.dto.PageResponse;
import com.example.materialcompare.service.MaterialService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/materials")
public class MaterialController {

    private final MaterialService service;

    public MaterialController(MaterialService service) {
        this.service = service;
    }

    @GetMapping
    public PageResponse<MaterialResponse> search(@Valid @ModelAttribute MaterialSearchRequest request) {
        return service.search(request);
    }

    @GetMapping("/{id}")
    public MaterialResponse findById(@PathVariable Long id) {
        return service.findById(id);
    }
}
