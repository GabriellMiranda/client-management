CREATE TABLE person_status_type (
    id serial4 NOT NULL,
    code varchar(100) NOT NULL,
    "desc" varchar(200) NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT person_status_type_pkey PRIMARY KEY (id)
);

CREATE UNIQUE INDEX person_status_type_code_idx
ON person_status_type USING btree (code);

CREATE UNIQUE INDEX person_status_type_id_idx01
ON person_status_type USING btree (id);

CREATE INDEX idx_person_status_type_deleted_at
ON person_status_type USING btree (deleted_at);

INSERT INTO person_status_type (
    code,
    "desc"
) VALUES
(
    'AGUARDANDO_ANALISE',
    'Aguardando Análise'
),
(
    'PROCESSADO',
    'Processado'
);
