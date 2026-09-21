# Database Security Configuration

## Least Privilege Database User (PostgreSQL)

### Database User: `sigai_user`

This user follows the principle of least privilege for the SIGAI application.

### Required Permissions

```sql
-- Create the database user with limited privileges
CREATE USER sigai_user WITH PASSWORD 'secure_password_here';

-- Grant connect privilege
GRANT CONNECT ON DATABASE sigai TO sigai_user;

-- Grant usage on schema
GRANT USAGE ON SCHEMA public TO sigai_user;

-- Grant permissions on all tables (required for Django ORM)
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO sigai_user;

-- Grant permissions on all sequences (required for auto-increment IDs)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sigai_user;

-- Grant permissions on future tables and sequences
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO sigai_user;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO sigai_user;
```

### Permissions Breakdown

| Permission | Purpose | Tables Affected |
|------------|---------|-----------------|
| CONNECT | Allow connection to database | Database level |
| USAGE | Access schema | Schema level |
| SELECT | Read data | All tables |
| INSERT | Create new records | All tables |
| UPDATE | Modify existing records | All tables |
| DELETE | Remove records | All tables |
| USAGE (sequences) | Read sequence values | All sequences |
| SELECT (sequences) | Get next sequence value | All sequences |

### What is NOT Granted

- **SUPERUSER** - No administrative privileges
- **CREATEDB** - Cannot create databases
- **CREATEROLE** - Cannot create roles
- **REPLICATION** - No replication access
- **TRUNCATE** - Cannot truncate tables (bulk delete)
- **REFERENCES** - Cannot create foreign key constraints
- **TRIGGER** - Cannot create triggers
- **EXECUTE** - Cannot execute functions (unless specifically granted)

### Security Benefits

1. **SQL Injection Mitigation**: Even if SQL injection occurs, attacker cannot:
   - Drop tables
   - Modify schema
   - Create new tables
   - Access other databases
   - Perform administrative operations

2. **Data Integrity**: User cannot accidentally or maliciously:
   - Truncate entire tables
   - Modify database structure
   - Create unauthorized access

3. **Audit Trail**: All actions are performed under specific user identity

### Environment-Specific Configuration

#### Development (SQLite)
- Uses file-based SQLite database
- No user permissions needed (file system permissions apply)
- Database file: `backend/db.sqlite3`

#### Production (PostgreSQL)
- Uses PostgreSQL with `sigai_user`
- SSL connection required (`sslmode: require`)
- Configured in `config/settings/production.py`

### Connection Security

Production database connection uses:
- **SSL Mode**: `require` - Forces SSL encryption
- **TLS Version**: TLS 1.2+ (PostgreSQL default)
- **Certificate Verification**: Server certificate validation

### Monitoring

Monitor for:
- Failed connection attempts
- Unusual query patterns
- Privilege escalation attempts
- Connection from unexpected IPs

### Rotation

Rotate database credentials:
1. Change password in PostgreSQL
2. Update `DB_PASSWORD` in environment variables
3. Restart application
4. Verify connectivity

### Backup Considerations

The `sigai_user` has sufficient permissions for:
- Logical backups (pg_dump) - can read all data
- Application-level backups - can export data via API

For physical backups, use PostgreSQL superuser or dedicated backup user.
