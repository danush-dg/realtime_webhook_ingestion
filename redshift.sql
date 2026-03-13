CREATE TABLE public.payments (
    transaction_id VARCHAR(50),
    event_type VARCHAR(50),
    event_time TIMESTAMP,
    amount INT,
    status VARCHAR(20)
);

SELECT * FROM public.payments order by transaction_id asc;

