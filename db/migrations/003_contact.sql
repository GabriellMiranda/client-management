CREATE TABLE contact (
    id serial4 NOT NULL,

    person_id int4 NOT NULL,
    contact_type_id int4 NOT NULL,

    value varchar(255) NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT contact_pkey PRIMARY KEY (id),

    CONSTRAINT contact_person_fk
        FOREIGN KEY (person_id)
        REFERENCES person(id),

    CONSTRAINT contact_contact_type_fk
        FOREIGN KEY (contact_type_id)
        REFERENCES contact_type(id)
);

CREATE UNIQUE INDEX contact_id_idx01
ON contact USING btree (id);

CREATE INDEX idx_contact_person_id
ON contact USING btree (person_id);

CREATE INDEX idx_contact_deleted_at
ON contact USING btree (deleted_at);
