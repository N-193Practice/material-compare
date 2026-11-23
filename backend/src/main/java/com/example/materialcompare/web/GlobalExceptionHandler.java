package com.example.materialcompare.web;

import com.example.materialcompare.service.MaterialNotFoundException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.AuthenticationException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

/**
 * エラーは RFC 9457 (ProblemDetail) 形式で返す。
 * バリデーションエラー等の Spring MVC 標準例外は ResponseEntityExceptionHandler が 400 系で返す。
 * スタックトレースや SQL などの内部情報はレスポンスに含めず、ログにだけ出す。
 */
@RestControllerAdvice
public class GlobalExceptionHandler extends ResponseEntityExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(MaterialNotFoundException.class)
    public ProblemDetail handleNotFound(MaterialNotFoundException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, "指定された建材は見つかりません");
    }

    @ExceptionHandler(Exception.class)
    public ProblemDetail handleUnexpected(Exception e) throws Exception {
        // 認証・認可の例外は Spring Security に任せる（401/403 を正しく返すため）
        if (e instanceof AccessDeniedException || e instanceof AuthenticationException) {
            throw e;
        }
        log.error("Unexpected error", e);
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, "サーバーエラーが発生しました");
    }
}
