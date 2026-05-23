-- Tabela base referenciada por contact e person_status
CREATE TABLE person (
    id serial4 NOT NULL,
    name varchar(255) NOT NULL,
    request_type varchar(200) NOT NULL,
    net_worth numeric(15, 2) NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT person_pkey PRIMARY KEY (id)
);

CREATE UNIQUE INDEX person_id_idx01
ON person USING btree (id);

CREATE INDEX idx_person_deleted_at
ON person USING btree (deleted_at);
