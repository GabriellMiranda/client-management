-- Tabela para controle de idempotência de webhooks
CREATE TABLE webhook_event (
    id serial4 NOT NULL,
    event_id varchar(255) NOT NULL,
    processed_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,

    created_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    modified_at timestamp(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at timestamp(6) NULL,

    CONSTRAINT webhook_event_pkey PRIMARY KEY (id)
);

CREATE UNIQUE INDEX webhook_event_event_id_idx01
ON webhook_event USING btree (event_id);

CREATE INDEX idx_webhook_event_deleted_at
ON webhook_event USING btree (deleted_at);
