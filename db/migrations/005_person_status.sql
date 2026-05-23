CREATE TABLE person_status (
    id serial4 NOT NULL,

    person_id int4 NOT NULL,
    person_status_type_id int4 NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT person_status_pkey PRIMARY KEY (id),

    CONSTRAINT person_status_person_fk
        FOREIGN KEY (person_id)
        REFERENCES person(id),

    CONSTRAINT person_status_type_fk
        FOREIGN KEY (person_status_type_id)
        REFERENCES person_status_type(id)
);

CREATE UNIQUE INDEX person_status_id_idx01
ON person_status USING btree (id);

CREATE INDEX idx_person_status_person_id
ON person_status USING btree (person_id);

CREATE INDEX idx_person_status_deleted_at
ON person_status USING btree (deleted_at);
