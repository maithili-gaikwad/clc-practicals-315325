# Practical 6: Create a File System Using HDFS (Hadoop Distributed File System)

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 6.1 / CO3):** Create a File system on Cloud.

---

## 1. Aim
To configure and operate a Hadoop Distributed File System (HDFS) demonstrating NameNode metadata management, DataNode block storage, replication, heartbeat monitoring, and fault-tolerant file recovery.

## 2. HDFS Configuration Procedure (Pseudo-Distributed Mode)
1. Install Java (JDK 11) and Apache Hadoop (`hadoop-3.3.x`), and set `JAVA_HOME` and `HADOOP_HOME`.
2. Configure `core-site.xml` with `fs.defaultFS = hdfs://localhost:9000`.
3. Configure `hdfs-site.xml` with replication factor (`dfs.replication`), block size (`dfs.blocksize`), NameNode directory, and DataNode directory.
4. Format the NameNode filesystem:
   ```bash
   hdfs namenode -format
   ```
5. Start HDFS daemons:
   ```bash
   start-dfs.sh
   jps
   ```
6. Perform HDFS file system operations:
   ```bash
   hdfs dfs -mkdir -p /user/cloudlab/input
   hdfs dfs -put sample_log.txt /user/cloudlab/input/
   hdfs dfs -ls /user/cloudlab/input
   hdfs dfs -cat /user/cloudlab/input/sample_log.txt
   hdfs fsck /user/cloudlab/input/sample_log.txt -files -blocks -locations
   hdfs dfs -get /user/cloudlab/input/sample_log.txt ./retrieved_log.txt
   ```

## 3. Files Included
- `core-site.xml` — Hadoop core filesystem configuration.
- `hdfs-site.xml` — HDFS replication, block size, and storage path settings.
- `hdfs_simulator.py` — Runnable Python HDFS engine implementing NameNode block allocation, 4-DataNode cluster with replication factor 3, heartbeat checks, simulated DataNode failure, automatic re-replication, and file reconstruction.

### Run Command
```bash
python hdfs_simulator.py
```
