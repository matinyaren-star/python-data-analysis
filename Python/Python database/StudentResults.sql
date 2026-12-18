create table results (
    studentno	int,
    education	char(5),
    course		varchar(6),
    quarter     int,
    result   	decimal(3,1),
    
    constraint pk_results
        primary key (studentno, course, quarter)
);

insert into results values (101, 'MBO',  'DBS21', 201801, 4.3 );
insert into results values (103, 'HAVO', 'DBS21', 201801, 3.3 );
insert into results values (133, 'VWO',  'BK21' , 201803, 7.9 );
insert into results values (128, 'MBO',  'BK21' , 201803, 6.9 );
insert into results values (101, 'MBO',  'DBS21', 201803, 4.7 );
insert into results values (103, 'HAVO', 'DBS21', 201803, 5.3 );
insert into results values (109, 'MBO',  'DBS21', 201803, 5.1 );
insert into results values (111, 'MBO',  'DBS21', 201803, 5.7 );
insert into results values (114, 'MBO',  'DBS21', 201803, 3.7 );
insert into results values (116, 'MBO',  'DBS21', 201803, 8.0 );
insert into results values (124, 'MBO',  'DBS21', 201803, null);
insert into results values (128, 'MBO',  'DBS21', 201803, 6.2 );
insert into results values (131, 'HAVO', 'DBS21', 201803, 4.3 );
insert into results values (133, 'VWO',  'DBS21', 201803, 7.9 );
insert into results values (136, 'MBO',  'DBS21', 201803, null);
insert into results values (140, 'MBO',  'DBS21', 201803, 4.6 );
insert into results values (143, 'MBO',  'DBS21', 201803, 4.5 );
insert into results values (104, 'VWO',  'ICB21', 201803, 5.4 );
insert into results values (109, 'MBO',  'ICB21', 201803, 6.6 );
insert into results values (123, 'MBO',  'ICB21', 201803, null);
insert into results values (124, 'MBO',  'ICB21', 201803, 4.6 );
insert into results values (133, 'VWO',  'ICB21', 201803, 6.9 );
insert into results values (139, 'VWO',  'ICB21', 201803, null);
insert into results values (140, 'MBO',  'ICB21', 201803, 8.6 );
insert into results values (141, 'HAVO', 'ICB21', 201803, 6.3 );
insert into results values (101, 'MBO',  'DBS21', 201901, 6.3 );
insert into results values (103, 'HAVO', 'DBS21', 201901, null);
insert into results values (104, 'MBO',  'DBS21', 201901, 6.3 );
insert into results values (106, 'MBO',  'DBS21', 201901, 4.4 );
insert into results values (108, 'MBO',  'DBS21', 201901, 7.3 );
insert into results values (109, 'MBO',  'DBS21', 201901, 6.7 );
insert into results values (112, 'VWO',  'DBS21', 201901, 3.3 );
insert into results values (114, 'MBO',  'DBS21', 201901, 6.7 );
insert into results values (115, 'MBO',  'DBS21', 201901, 6.3 );
insert into results values (117, 'HAVO', 'DBS21', 201901, 4.6 );
insert into results values (123, 'MBO',  'DBS21', 201901, null);
insert into results values (124, 'MBO',  'DBS21', 201901, 4.6 );
insert into results values (126, 'MBO',  'DBS21', 201901, 6.3 );
insert into results values (129, 'MBO',  'DBS21', 201901, 6.6 );
insert into results values (131, 'HAVO', 'DBS21', 201901, 4.3 );
insert into results values (136, 'MBO',  'DBS21', 201901, 9.3 );
insert into results values (139, 'VWO',  'DBS21', 201901, null);
insert into results values (140, 'MBO',  'DBS21', 201901, 8.6 );
insert into results values (141, 'HAVO', 'DBS21', 201901, 3.3 );
insert into results values (143, 'MBO',  'DBS21', 201901, 4.5 );
insert into results values (101, 'MBO',  'ICB21', 201801, 6.6 );
insert into results values (102, 'MBO',  'ICB21', 201801, 7.3 );
insert into results values (106, 'MBO',  'ICB21', 201901, 3.3 );
insert into results values (104, 'VWO',  'ICB21', 201901, 5.5 );
insert into results values (111, 'HAVO', 'ICB21', 201901, 7.3 );
insert into results values (112, 'VWO',  'ICB21', 201901, 3.3 );
insert into results values (114, 'MBO',  'ICB21', 201901, 6.7 );
insert into results values (115, 'MBO',  'ICB21', 201901, 6.3 );
insert into results values (117, 'HAVO', 'ICB21', 201901, 4.6 );
insert into results values (124, 'MBO',  'ICB21', 201901, 7.6 );
insert into results values (126, 'MBO',  'ICB21', 201901, 6.3 );
insert into results values (128, 'MBO',  'ICB21', 201901, 5.5 );
insert into results values (129, 'MBO',  'ICB21', 201901, 6.6 );
insert into results values (131, 'HAVO', 'ICB21', 201901, 4.3 );
insert into results values (136, 'MBO',  'ICB21', 201901, 9.3 );
insert into results values (143, 'MBO',  'ICB21', 201901, 4.5 );