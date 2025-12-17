USE loanlink_db;

INSERT INTO users (email, username, password, full_name, is_active, is_verified) VALUES
('raj.kumar@email.com', 'raj_kumar', 'hashed_pass', 'Raj Kumar', TRUE, TRUE),
('priya.sharma@email.com', 'priya_sharma', 'hashed_pass', 'Priya Sharma', TRUE, TRUE),
('amit.patel@email.com', 'amit_patel', 'hashed_pass', 'Amit Patel', TRUE, TRUE),
('neha.singh@email.com', 'neha_singh', 'hashed_pass', 'Neha Singh', TRUE, TRUE),
('vikram.reddy@email.com', 'vikram_reddy', 'hashed_pass', 'Vikram Reddy', TRUE, TRUE),
('ananya.iyer@email.com', 'ananya_iyer', 'hashed_pass', 'Ananya Iyer', TRUE, TRUE),
('rohit.mehta@email.com', 'rohit_mehta', 'hashed_pass', 'Rohit Mehta', TRUE, TRUE),
('kavya.nair@email.com', 'kavya_nair', 'hashed_pass', 'Kavya Nair', TRUE, TRUE),
('arun.desai@email.com', 'arun_desai', 'hashed_pass', 'Arun Desai', TRUE, TRUE),
('sanya.chopra@email.com', 'sanya_chopra', 'hashed_pass', 'Sanya Chopra', TRUE, TRUE),
('deepak.verma@email.com', 'deepak_verma', 'hashed_pass', 'Deepak Verma', TRUE, TRUE),
('meera.rao@email.com', 'meera_rao', 'hashed_pass', 'Meera Rao', TRUE, TRUE),
('karan.gupta@email.com', 'karan_gupta', 'hashed_pass', 'Karan Gupta', TRUE, TRUE),
('ishita.joshi@email.com', 'ishita_joshi', 'hashed_pass', 'Ishita Joshi', TRUE, TRUE),
('manish.pillai@email.com', 'manish_pillai', 'hashed_pass', 'Manish Pillai', TRUE, TRUE),
('ritu.saxena@email.com', 'ritu_saxena', 'hashed_pass', 'Ritu Saxena', TRUE, TRUE),
('varun.malhotra@email.com', 'varun_malhotra', 'hashed_pass', 'Varun Malhotra', TRUE, TRUE),
('pooja.das@email.com', 'pooja_das', 'hashed_pass', 'Pooja Das', TRUE, TRUE);

INSERT INTO user_profiles (user_id, full_name, date_of_birth, gender, city, state, aadhaar_number, pan_number, aadhaar_verified, pan_verified, credit_score, monthly_income, employment_type, existing_monthly_debt, bank_grade) VALUES
(1, 'Raj Kumar', '1985-03-15', 'Male', 'Mumbai', 'Maharashtra', 'XXXX-XXXX-1234', 'ABCDE1234F', TRUE, TRUE, 780, 85000.00, 'Salaried', 12000.00, 'A'),
(2, 'Priya Sharma', '1990-07-22', 'Female', 'Delhi', 'Delhi', 'XXXX-XXXX-2345', 'BCDEF2345G', TRUE, TRUE, 765, 72000.00, 'Salaried', 8000.00, 'A'),
(3, 'Amit Patel', '1988-11-10', 'Male', 'Ahmedabad', 'Gujarat', 'XXXX-XXXX-3456', 'CDEFG3456H', TRUE, TRUE, 792, 95000.00, 'Self-Employed', 15000.00, 'A'),
(4, 'Neha Singh', '1992-05-18', 'Female', 'Bangalore', 'Karnataka', 'XXXX-XXXX-4567', 'DEFGH4567I', TRUE, TRUE, 720, 55000.00, 'Salaried', 10000.00, 'B'),
(5, 'Vikram Reddy', '1987-09-25', 'Male', 'Hyderabad', 'Telangana', 'XXXX-XXXX-5678', 'EFGHI5678J', TRUE, TRUE, 735, 68000.00, 'Salaried', 12000.00, 'B'),
(6, 'Ananya Iyer', '1991-12-08', 'Female', 'Chennai', 'Tamil Nadu', 'XXXX-XXXX-6789', 'FGHIJ6789K', TRUE, TRUE, 715, 48000.00, 'Salaried', 7000.00, 'B'),
(7, 'Rohit Mehta', '1989-04-14', 'Male', 'Pune', 'Maharashtra', 'XXXX-XXXX-7890', 'GHIJK7890L', TRUE, TRUE, 728, 62000.00, 'Self-Employed', 9000.00, 'B'),
(8, 'Kavya Nair', '1993-08-30', 'Female', 'Kochi', 'Kerala', 'XXXX-XXXX-8901', 'HIJKL8901M', TRUE, TRUE, 680, 42000.00, 'Salaried', 8000.00, 'C'),
(9, 'Arun Desai', '1986-02-20', 'Male', 'Surat', 'Gujarat', 'XXXX-XXXX-9012', 'IJKLM9012N', TRUE, TRUE, 665, 38000.00, 'Salaried', 6000.00, 'C'),
(10, 'Sanya Chopra', '1994-06-12', 'Female', 'Jaipur', 'Rajasthan', 'XXXX-XXXX-0123', 'JKLMN0123O', TRUE, TRUE, 692, 45000.00, 'Salaried', 7500.00, 'C'),
(11, 'Deepak Verma', '1990-10-05', 'Male', 'Lucknow', 'Uttar Pradesh', 'XXXX-XXXX-1235', 'KLMNO1235P', TRUE, TRUE, 675, 40000.00, 'Self-Employed', 5000.00, 'C'),
(12, 'Meera Rao', '1995-01-28', 'Female', 'Visakhapatnam', 'Andhra Pradesh', 'XXXX-XXXX-2346', 'LMNOP2346Q', TRUE, TRUE, 620, 32000.00, 'Salaried', 6000.00, 'D'),
(13, 'Karan Gupta', '1991-03-17', 'Male', 'Chandigarh', 'Punjab', 'XXXX-XXXX-3457', 'MNOPQ3457R', TRUE, TRUE, 605, 28000.00, 'Salaried', 4000.00, 'D'),
(14, 'Ishita Joshi', '1993-09-09', 'Female', 'Indore', 'Madhya Pradesh', 'XXXX-XXXX-4568', 'NOPQR4568S', TRUE, TRUE, 635, 35000.00, 'Salaried', 5500.00, 'D'),
(15, 'Manish Pillai', '1988-07-21', 'Male', 'Thiruvananthapuram', 'Kerala', 'XXXX-XXXX-5679', 'OPQRS5679T', TRUE, TRUE, 615, 30000.00, 'Self-Employed', 4500.00, 'D'),
(16, 'Ritu Saxena', '1992-11-15', 'Female', 'Bhopal', 'Madhya Pradesh', 'XXXX-XXXX-6780', 'PQRST6780U', FALSE, TRUE, 645, 33000.00, 'Salaried', 6200.00, 'D'),
(17, 'Varun Malhotra', '1987-05-03', 'Male', 'Gurgaon', 'Haryana', 'XXXX-XXXX-7891', 'QRSTU7891V', TRUE, TRUE, 755, 88000.00, 'Salaried', 14000.00, 'A'),
(18, 'Pooja Das', '1994-12-19', 'Female', 'Kolkata', 'West Bengal', 'XXXX-XXXX-8902', 'RSTUV8902W', TRUE, TRUE, 708, 52000.00, 'Salaried', 9000.00, 'B');

INSERT INTO loan_policies (bank_name, loan_type, min_credit_score, min_monthly_income, allowed_bank_grades, employment_types_allowed, min_loan_amount, max_loan_amount, interest_rate, max_tenure_months, policy_description, is_active) VALUES
('HDFC Bank', 'Personal', 750, 50000.00, JSON_ARRAY('A'), JSON_ARRAY('Salaried', 'Self-Employed'), 100000.00, 4000000.00, 10.50, 60, 'Premium personal loan for high-credit customers', TRUE),
('ICICI Bank', 'Personal', 700, 40000.00, JSON_ARRAY('A', 'B'), JSON_ARRAY('Salaried', 'Self-Employed'), 50000.00, 2500000.00, 11.75, 60, 'Standard personal loan', TRUE),
('State Bank of India', 'Personal', 650, 30000.00, JSON_ARRAY('B', 'C'), JSON_ARRAY('Salaried'), 30000.00, 1500000.00, 13.25, 48, 'Affordable personal loan for salaried', TRUE),
('Bajaj Finserv', 'Personal', 600, 25000.00, JSON_ARRAY('C', 'D'), JSON_ARRAY('Salaried', 'Self-Employed'), 50000.00, 1000000.00, 15.50, 36, 'Inclusive personal loan', TRUE),
('HDFC Bank', 'Home', 750, 60000.00, JSON_ARRAY('A'), JSON_ARRAY('Salaried', 'Self-Employed'), 500000.00, 10000000.00, 8.50, 240, 'Low-interest home loan', TRUE),
('State Bank of India', 'Home', 700, 50000.00, JSON_ARRAY('A', 'B'), JSON_ARRAY('Salaried', 'Self-Employed'), 300000.00, 7500000.00, 9.25, 240, 'Standard home loan', TRUE),
('ICICI Bank', 'Education', 650, 35000.00, JSON_ARRAY('B', 'C'), JSON_ARRAY('Salaried', 'Self-Employed'), 100000.00, 2000000.00, 10.75, 84, 'Education loan for higher studies', TRUE),
('Axis Bank', 'Business', 700, 50000.00, JSON_ARRAY('A', 'B'), JSON_ARRAY('Self-Employed'), 200000.00, 5000000.00, 12.50, 60, 'Business loan for entrepreneurs', TRUE),
('Kotak Mahindra Bank', 'Personal', 680, 38000.00, JSON_ARRAY('B', 'C'), JSON_ARRAY('Salaried'), 75000.00, 2000000.00, 12.25, 48, 'Mid-tier personal loan', TRUE),
('IndusInd Bank', 'Personal', 760, 75000.00, JSON_ARRAY('A'), JSON_ARRAY('Salaried', 'Self-Employed'), 200000.00, 5000000.00, 10.25, 60, 'Premium personal loan with lowest rates', TRUE);
