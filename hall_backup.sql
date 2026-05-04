-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: hall_booking_system
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `approval_log`
--

DROP TABLE IF EXISTS `approval_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `approval_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int DEFAULT NULL,
  `action` enum('approved','rejected','rescheduled') DEFAULT NULL,
  `action_by` int DEFAULT NULL,
  `remarks` text,
  `action_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `approval_log`
--

LOCK TABLES `approval_log` WRITE;
/*!40000 ALTER TABLE `approval_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `approval_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `bookings`
--

DROP TABLE IF EXISTS `bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bookings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` varchar(50) DEFAULT NULL,
  `hall_id` int DEFAULT NULL,
  `user_id` int DEFAULT NULL,
  `date` date NOT NULL,
  `session` enum('FN','AN','Full','Custom') DEFAULT 'Custom',
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `purpose` text NOT NULL,
  `status` enum('pending','Approved','rejected','confirmed','cancelled','forwarded') DEFAULT 'pending',
  `indenter_name` varchar(255) DEFAULT NULL,
  `indenter_email` varchar(255) DEFAULT NULL,
  `designation` varchar(255) DEFAULT NULL,
  `division` varchar(255) DEFAULT NULL,
  `contact_no` varchar(20) DEFAULT NULL,
  `participants` int DEFAULT NULL,
  `event_type` varchar(100) DEFAULT NULL,
  `live_streaming` tinyint(1) DEFAULT '0',
  `audio_system` tinyint(1) DEFAULT '0',
  `projector` tinyint(1) DEFAULT '0',
  `ppt_setup` tinyint(1) DEFAULT '0',
  `lighting` tinyint(1) DEFAULT '0',
  `video_conference` tinyint(1) DEFAULT '0',
  `stage_required` tinyint(1) DEFAULT '0',
  `assigned_incharge_id` int DEFAULT NULL,
  `admin_remarks` text,
  `incharge_remarks` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `booking_id` (`booking_id`),
  KEY `hall_id` (`hall_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`hall_id`) REFERENCES `halls` (`id`),
  CONSTRAINT `bookings_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bookings`
--

LOCK TABLES `bookings` WRITE;
/*!40000 ALTER TABLE `bookings` DISABLE KEYS */;
INSERT INTO `bookings` VALUES (1,'NIIST-0000001',2,1,'2026-03-07','FN','09:00:00','13:00:00','sdasd','rejected','sruthi','it@gmail.com','techn','its','6382805887',2000,'Conclave',1,1,1,1,1,1,1,NULL,'bn,mhj',NULL,'2026-03-06 06:39:01'),(2,'NIIST-0000002',4,1,'2026-03-07','AN','14:00:00','17:30:00','sdsad','Approved','sdS','e@gmai.com','SRU','IT','6382805887',23,'Conclave',1,0,1,0,0,1,1,2,NULL,NULL,'2026-03-06 06:39:50'),(3,'NIIST-0000003',1,1,'2026-03-11','AN','14:00:00','17:30:00','sdasd','rejected','sruthi','Sru@gmil.com','fdfsdf','asd','9400269908',12,'Conclave',1,1,1,1,0,1,1,NULL,'mo',NULL,'2026-03-06 06:40:37'),(4,'NIIST-0000004',1,1,'2026-03-11','FN','09:00:00','13:00:00','dfd','rejected','sruthi','a@gmail.com','dsfds','dsfdsf','9786829296',23,'Conclave',1,1,0,0,1,1,0,NULL,'jhu',NULL,'2026-03-06 06:41:51'),(5,'NIIST-0000005',1,1,'2026-03-13','FN','09:00:00','13:00:00','SDSAd','rejected','czxv','s@gmail.com','SDSd','tu','9786829296',23,'Conclave',0,0,0,0,0,1,0,NULL,'Zc',NULL,'2026-03-10 06:51:55'),(6,'NIIST-0000006',4,1,'2026-03-12','FN','09:00:00','13:00:00','ghgfg','Approved','x','sru@gmail.com',' fcc ','vcv','6382805887',200,'Workshop',1,0,0,0,1,0,1,2,NULL,NULL,'2026-03-11 09:03:03');
/*!40000 ALTER TABLE `bookings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cancellation_log`
--

DROP TABLE IF EXISTS `cancellation_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cancellation_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int DEFAULT NULL,
  `cancelled_by` int DEFAULT NULL,
  `reason` text,
  `cancelled_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cancellation_log`
--

LOCK TABLES `cancellation_log` WRITE;
/*!40000 ALTER TABLE `cancellation_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `cancellation_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `halls`
--

DROP TABLE IF EXISTS `halls`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `halls` (
  `id` int NOT NULL AUTO_INCREMENT,
  `hall_name` varchar(100) NOT NULL,
  `capacity` int DEFAULT NULL,
  `status` enum('active','maintenance') DEFAULT 'active',
  PRIMARY KEY (`id`),
  UNIQUE KEY `hall_name` (`hall_name`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `halls`
--

LOCK TABLES `halls` WRITE;
/*!40000 ALTER TABLE `halls` DISABLE KEYS */;
INSERT INTO `halls` VALUES (1,'Main Auditorium',250,'active'),(2,'Board Room',20,'active'),(3,'Seminar Hall',80,'active'),(4,'Committee Hall',40,'active');
/*!40000 ALTER TABLE `halls` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `slot_lock`
--

DROP TABLE IF EXISTS `slot_lock`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `slot_lock` (
  `id` int NOT NULL AUTO_INCREMENT,
  `hall_id` int DEFAULT NULL,
  `date` date DEFAULT NULL,
  `start_time` time DEFAULT NULL,
  `end_time` time DEFAULT NULL,
  `locked_by` int DEFAULT NULL,
  `locked_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `slot_lock`
--

LOCK TABLES `slot_lock` WRITE;
/*!40000 ALTER TABLE `slot_lock` DISABLE KEYS */;
/*!40000 ALTER TABLE `slot_lock` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  `email` varchar(150) NOT NULL,
  `role` enum('admin','hod','employee','incharge') DEFAULT 'employee',
  `department` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'System Admin','admin@niist.res.in','admin','Administration'),(2,'Incharge A','inchargeA@niist.res.in','incharge','Facilities');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-11 15:55:15
