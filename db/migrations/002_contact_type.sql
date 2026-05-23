CREATE TABLE contact_type (
    id serial4 NOT NULL,
    code varchar(100) NOT NULL,
    "desc" varchar(200) NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT contact_type_pkey PRIMARY KEY (id)
);

CREATE UNIQUE INDEX contact_type_code_idx
ON contact_type USING btree (code);

CREATE UNIQUE INDEX contact_type_id_idx01
ON contact_type USING btree (id);

CREATE INDEX idx_contact_type_deleted_at
ON contact_type USING btree (deleted_at);

INSERT INTO contact_type (
    code,
    "desc"
) VALUES
(
    'EMAIL',
    'E-mail'
),
(
    'PHONE',
    'Celular'
);
