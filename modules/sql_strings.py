'''String constants for SQL queries'''

DB_MAP_INIT = (
"CREATE TABLE IF NOT EXISTS maps ("
"map_id INTEGER PRIMARY KEY AUTOINCREMENT,"
"name VARCHAR(65535),"
"artist VARCHAR(65535),"
"difficulty VARCHAR(65535),"
"length REAL,"
"bpm REAL,"
"notes INT,"
"longnotes INT,"
"import_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP"
");"
)

DB_SCORES_INIT = (
"CREATE TABLE IF NOT EXISTS score ("
"score_id INTEGER PRIMARY KEY AUTOINCREMENT,"
"map_id INT NOT NULL,"
"score INT,"
"excellent INT,"
"good INT,"
"ok INT,"
"bad INT,"
"miss INT,"
"combo INT,"
"score_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,"
"replay BLOB,"
"FOREIGN KEY (map_id) REFERENCES maps(map_id)"
");"
)

STORE_MAP_SQL = (
"INSERT INTO maps (name, artist, difficulty, length, bpm, notes, longnotes)"
"VALUES (?, ?, ?, ?, ?, ?, ?)"
)

CHECK_IF_MAP_EXISTS_SQL = (
"SELECT EXISTS ("
"SELECT 1 "
"FROM maps "
"WHERE name = ? AND artist = ? AND difficulty = ?"
");"
)

EDIT_MAP_SQL = (
'UPDATE maps '
'SET length = ?, bpm = ?, notes = ?, longnotes = ? '
'WHERE name = ? AND artist = ? AND difficulty = ?;'
)
