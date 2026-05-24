-- =========================================================
-- TABELA PERSON_TYPE
-- =========================================================
CREATE TABLE person_type (
    id serial4 NOT NULL,
    code varchar(50) NOT NULL,
    description varchar(255) NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT person_type_pkey PRIMARY KEY (id),
    CONSTRAINT person_type_code_unique UNIQUE (code)
);

CREATE UNIQUE INDEX person_type_id_idx01
ON person_type USING btree (id);

CREATE INDEX idx_person_type_deleted_at
ON person_type USING btree (deleted_at);


-- =========================================================
-- ALTER PERSON (ligação com person_type)
-- =========================================================
ALTER TABLE person
ADD COLUMN person_type_id integer;

ALTER TABLE person
ADD CONSTRAINT fk_person_person_type
FOREIGN KEY (person_type_id)
REFERENCES person_type (id);


-- =========================================================
-- SEED DATA (2 registros CLIENTE)
-- =========================================================

-- tipos
INSERT INTO person_type (code, description)
VALUES
('CLIENTE', 'Pessoa cliente do sistema'),
('ADMINISTRADOR', 'Pessoa administradora do sistema');