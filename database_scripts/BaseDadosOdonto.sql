-- --------------------------------------------------------
-- Servidor:                     localhost
-- Versão do servidor:           8.0.33 - MySQL Community Server - GPL
-- OS do Servidor:               Win64
-- HeidiSQL Versão:              12.11.0.7065
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;


-- Copiando estrutura do banco de dados para festugatto
CREATE DATABASE IF NOT EXISTS `festugatto` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `festugatto`;

-- Copiando estrutura para tabela festugatto.calendario_anual
CREATE TABLE IF NOT EXISTS `calendario_anual` (
  `data_cal` date NOT NULL DEFAULT '0000-00-00',
  `descricao` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`data_cal`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.consultas
CREATE TABLE IF NOT EXISTS `consultas` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `data_ini` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  `data_fim` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  `id_paciente` smallint NOT NULL,
  `id_medico` smallint NOT NULL,
  `id_procedimento` smallint NOT NULL,
  `id_situacao` smallint NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=92211 DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.convenios
CREATE TABLE IF NOT EXISTS `convenios` (
  `id` smallint unsigned NOT NULL AUTO_INCREMENT,
  `nome` varchar(30) DEFAULT NULL,
  `vigente` varchar(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.fluxo_situacoes
CREATE TABLE IF NOT EXISTS `fluxo_situacoes` (
  `situacao_inicial` smallint NOT NULL,
  `proxima_situacao` smallint NOT NULL,
  PRIMARY KEY (`situacao_inicial`,`proxima_situacao`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.medicos
CREATE TABLE IF NOT EXISTS `medicos` (
  `id` smallint unsigned NOT NULL AUTO_INCREMENT,
  `nome` varchar(30) DEFAULT NULL,
  `vigente` varchar(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.medicos_disp
CREATE TABLE IF NOT EXISTS `medicos_disp` (
  `id_medico` smallint NOT NULL,
  `dia_semana` smallint NOT NULL DEFAULT '0',
  `hora_ini` time DEFAULT NULL,
  `hora_fim` time DEFAULT NULL,
  PRIMARY KEY (`id_medico`,`dia_semana`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.medicos_ferias
CREATE TABLE IF NOT EXISTS `medicos_ferias` (
  `id_medico` smallint NOT NULL,
  `data_ini` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `data_fim` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00'
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.pacientes
CREATE TABLE IF NOT EXISTS `pacientes` (
  `id` smallint NOT NULL AUTO_INCREMENT,
  `nome` varchar(50) DEFAULT NULL,
  `telefone` varchar(13) DEFAULT NULL,
  `documento` varchar(14) DEFAULT NULL,
  `tipo_documento` tinyint unsigned DEFAULT NULL,
  `id_convenio` smallint NOT NULL,
  `no_pac_convenio` varchar(15) DEFAULT NULL,
  `tel_resid` varchar(13) DEFAULT NULL,
  `tel_com` varchar(13) DEFAULT NULL,
  `vigente` varchar(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23897 DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.pacientes_lista_espera
CREATE TABLE IF NOT EXISTS `pacientes_lista_espera` (
  `id_paciente` smallint NOT NULL,
  `id_medico` smallint NOT NULL,
  `id_procedimento` smallint NOT NULL,
  `posicao` smallint DEFAULT NULL,
  PRIMARY KEY (`id_paciente`,`id_medico`,`id_procedimento`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.parametros
CREATE TABLE IF NOT EXISTS `parametros` (
  `nome_param` varchar(30) NOT NULL DEFAULT '',
  `desc_param` varchar(100) DEFAULT NULL,
  `valor` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`nome_param`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.procedimentos
CREATE TABLE IF NOT EXISTS `procedimentos` (
  `id` smallint unsigned NOT NULL AUTO_INCREMENT,
  `nome` varchar(30) DEFAULT NULL,
  `duracao` smallint DEFAULT NULL,
  `vigente` varchar(1) DEFAULT NULL,
  `rechamada` int DEFAULT '0',
  `cor` int DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=194 DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

-- Copiando estrutura para tabela festugatto.situacoes
CREATE TABLE IF NOT EXISTS `situacoes` (
  `id` smallint NOT NULL,
  `descricao` varchar(20) DEFAULT NULL,
  `vigente` varchar(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Exportação de dados foi desmarcado.

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
