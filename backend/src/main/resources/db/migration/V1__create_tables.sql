CREATE TABLE manufacturers (
    id   BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE categories (
    id   BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE materials (
    id                   BIGINT AUTO_INCREMENT PRIMARY KEY,
    name                 VARCHAR(200)  NOT NULL,
    manufacturer_id      BIGINT        NOT NULL,
    category_id          BIGINT        NOT NULL,
    price                INT           NOT NULL,
    thermal_conductivity DECIMAL(6, 4),
    fire_resistance      VARCHAR(20),
    description          VARCHAR(1000),
    CONSTRAINT fk_materials_manufacturer FOREIGN KEY (manufacturer_id) REFERENCES manufacturers (id),
    CONSTRAINT fk_materials_category     FOREIGN KEY (category_id)     REFERENCES categories (id)
);

CREATE INDEX idx_materials_category ON materials (category_id);
CREATE INDEX idx_materials_price ON materials (price);
