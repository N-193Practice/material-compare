package com.example.materialcompare.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.header.writers.ReferrerPolicyHeaderWriter;

@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
            // --- 認可 ---
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/api/materials/**").permitAll()
                .requestMatchers("/api/auth/**").permitAll()
                .requestMatchers("/actuator/health").permitAll()
                .anyRequest().authenticated())

            // --- セッション: JWT(HttpOnly Cookie) 前提でサーバー側セッションは持たない ---
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))

            // --- CSRF: Cookie で認証するため必須 ---
            // spa() は XSRF-TOKEN Cookie の発行と X-XSRF-TOKEN ヘッダの検証を SPA 向けに一括設定する（BREACH 対策込み）。
            // Angular の HttpClient が POST/PUT/DELETE 時にヘッダを自動送信する。
            .csrf(csrf -> csrf.spa())

            // --- セキュリティヘッダー ---
            .headers(h -> h
                .contentSecurityPolicy(csp -> csp.policyDirectives(
                    "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'"))
                .frameOptions(f -> f.deny())
                .referrerPolicy(r -> r.policy(ReferrerPolicyHeaderWriter.ReferrerPolicy.STRICT_ORIGIN_WHEN_CROSS_ORIGIN)))

            // 未認証時はログイン画面へのリダイレクトではなく 401 を返す（SPA 向け）
            .exceptionHandling(e -> e.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
            .httpBasic(b -> b.disable())
            .formLogin(f -> f.disable());

        // TODO(11/23): JwtAuthenticationFilter を UsernamePasswordAuthenticationFilter の前に追加する
        return http.build();
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
