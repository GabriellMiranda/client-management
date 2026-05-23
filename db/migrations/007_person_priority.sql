-- Adiciona campo de prioridade na tabela person
ALTER TABLE person ADD COLUMN priority varchar(50) NULL;

CREATE INDEX idx_person_priority
ON person USING btree (priority);
