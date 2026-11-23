package com.example.materialcompare.web;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.materialcompare.config.SecurityConfig;
import com.example.materialcompare.dto.MaterialResponse;
import com.example.materialcompare.dto.PageResponse;
import com.example.materialcompare.service.MaterialNotFoundException;
import com.example.materialcompare.service.MaterialService;
import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(MaterialController.class)
@Import(SecurityConfig.class)
class MaterialControllerTest {

    @Autowired MockMvc mvc;
    @MockitoBean MaterialService service;

    private final MaterialResponse sample = new MaterialResponse(1L, "高性能グラスウール", "サンプル建材工業",
            "断熱材", 3200, new BigDecimal("0.0380"), "不燃", "");

    @Test
    void 未ログインでも建材を検索できる() throws Exception {
        when(service.search(any())).thenReturn(new PageResponse<>(List.of(sample), 1, 1, 0, 20));

        mvc.perform(get("/api/materials").param("keyword", "断熱"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content[0].name").value("高性能グラスウール"))
                .andExpect(jsonPath("$.totalElements").value(1));
    }

    @Test
    void キーワードが51文字以上なら400() throws Exception {
        mvc.perform(get("/api/materials").param("keyword", "あ".repeat(51)))
                .andExpect(status().isBadRequest());
    }

    @Test
    void 価格の下限が上限より大きいと400() throws Exception {
        mvc.perform(get("/api/materials").param("minPrice", "5000").param("maxPrice", "1000"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void 存在しないIDは404で内部情報を含まない() throws Exception {
        when(service.findById(999L)).thenThrow(new MaterialNotFoundException(999L));

        mvc.perform(get("/api/materials/999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.detail").value("指定された建材は見つかりません"))
                .andExpect(jsonPath("$.trace").doesNotExist());
    }

    @Test
    void セキュリティヘッダーが付与される() throws Exception {
        when(service.search(any())).thenReturn(new PageResponse<>(List.of(), 0, 0, 0, 20));

        mvc.perform(get("/api/materials"))
                .andExpect(header().string("X-Frame-Options", "DENY"))
                .andExpect(header().string("X-Content-Type-Options", "nosniff"))
                .andExpect(header().exists("Content-Security-Policy"));
    }

    @Test
    void CSRFトークンなしのPOSTは403() throws Exception {
        mvc.perform(post("/api/favorites")).andExpect(status().isForbidden());
    }

    @Test
    void CSRFトークンありでも未ログインのPOSTは401() throws Exception {
        mvc.perform(post("/api/favorites").with(csrf())).andExpect(status().isUnauthorized());
    }
}
