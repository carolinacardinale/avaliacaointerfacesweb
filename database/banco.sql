CREATE DATABASE IF NOT EXISTS socialdash
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE socialdash;

CREATE TABLE IF NOT EXISTS analises (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome_perfil VARCHAR(150) NOT NULL,
    usuario_instagram VARCHAR(100) NOT NULL,
    segmento VARCHAR(120) NOT NULL,
    seguidores INT UNSIGNED NOT NULL DEFAULT 0,
    total_posts INT UNSIGNED NOT NULL DEFAULT 0,
    bio TEXT,
    nota_perfil DECIMAL(5,1) NOT NULL,
    nota_identidade DECIMAL(5,1) NOT NULL,
    nota_conteudo DECIMAL(5,1) NOT NULL,
    nota_legendas DECIMAL(5,1) NOT NULL,
    nota_frequencia DECIMAL(5,1) NOT NULL,
    nota_engajamento DECIMAL(5,1) NOT NULL,
    nota_acessibilidade DECIMAL(5,1) NOT NULL,
    nota_geral DECIMAL(5,1) NOT NULL,
    classificacao VARCHAR(30) NOT NULL,
    pontos_fortes TEXT,
    melhorias TEXT,
    recomendacoes TEXT,
    resposta_ia JSON,
    data_analise DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
