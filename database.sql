CREATE DATABASE IF NOT EXISTS `crud python`;
USE `crud python`;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100),
    lastname VARCHAR(100),
    emailid VARCHAR(255) UNIQUE,
    password VARCHAR(255)
);
