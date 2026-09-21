#!/bin/bash

# SIGAI Database Backup Script
# Implements automated PostgreSQL backups with retention policy

# Configuration
BACKUP_DIR="/var/backups/sigai"
DB_NAME="${DB_NAME:-sigai}"
DB_USER="${DB_USER:-sigai_user}"
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"
RETENTION_DAYS=30
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/sigai_backup_${TIMESTAMP}.sql.gz"
LOG_FILE="${BACKUP_DIR}/backup.log"

# Create backup directory if it doesn't exist
mkdir -p "${BACKUP_DIR}"

# Function to log messages
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "${LOG_FILE}"
}

# Function to send alerts (implement your notification system)
send_alert() {
    local message="$1"
    # Example: Send email, Slack webhook, etc.
    # echo "${message}" | mail -s "SIGAI Backup Alert" admin@ministere.ma
    log "ALERT: ${message}"
}

# Function to perform backup
perform_backup() {
    log "Starting backup for database: ${DB_NAME}"
    
    # Check if pg_dump is available
    if ! command -v pg_dump &> /dev/null; then
        log "ERROR: pg_dump not found"
        send_alert "Backup failed: pg_dump not found"
        exit 1
    fi
    
    # Perform backup with compression
    if PGPASSWORD="${DB_PASSWORD}" pg_dump \
        -h "${DB_HOST}" \
        -p "${DB_PORT}" \
        -U "${DB_USER}" \
        -d "${DB_NAME}" \
        --format=plain \
        --no-owner \
        --no-acl \
        --compress=9 \
        --file="${BACKUP_FILE}" 2>> "${LOG_FILE}"; then
        
        # Check if backup file was created
        if [ -f "${BACKUP_FILE}" ]; then
            local file_size=$(du -h "${BACKUP_FILE}" | cut -f1)
            log "Backup successful: ${BACKUP_FILE} (${file_size})"
            
            # Set appropriate permissions
            chmod 600 "${BACKUP_FILE}"
            
            # Clean old backups
            clean_old_backups
            
            return 0
        else
            log "ERROR: Backup file not created"
            send_alert "Backup failed: file not created"
            return 1
        fi
    else
        log "ERROR: Backup command failed"
        send_alert "Backup failed: pg_dump command failed"
        return 1
    fi
}

# Function to clean old backups
clean_old_backups() {
    log "Cleaning backups older than ${RETENTION_DAYS} days"
    
    # Find and delete old backup files
    local deleted_count=$(find "${BACKUP_DIR}" -name "sigai_backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete -print | wc -l)
    
    log "Deleted ${deleted_count} old backup(s)"
}

# Function to verify backup integrity
verify_backup() {
    local backup_file="$1"
    
    log "Verifying backup: ${backup_file}"
    
    # Check if file is not empty
    if [ ! -s "${backup_file}" ]; then
        log "ERROR: Backup file is empty"
        send_alert "Backup verification failed: file is empty"
        return 1
    fi
    
    # Try to decompress and check SQL structure
    if gunzip -t "${backup_file}" 2>> "${LOG_FILE}"; then
        log "Backup integrity verified"
        return 0
    else
        log "ERROR: Backup file is corrupted"
        send_alert "Backup verification failed: file is corrupted"
        return 1
    fi
}

# Function to restore from backup
restore_backup() {
    local backup_file="$1"
    
    if [ ! -f "${backup_file}" ]; then
        log "ERROR: Backup file not found: ${backup_file}"
        exit 1
    fi
    
    log "Restoring from backup: ${backup_file}"
    
    # Perform restore
    if PGPASSWORD="${DB_PASSWORD}" gunzip -c "${backup_file}" | psql \
        -h "${DB_HOST}" \
        -p "${DB_PORT}" \
        -U "${DB_USER}" \
        -d "${DB_NAME}" 2>> "${LOG_FILE}"; then
        
        log "Restore successful"
        return 0
    else
        log "ERROR: Restore failed"
        send_alert "Restore failed"
        return 1
    fi
}

# Main execution
case "${1:-backup}" in
    backup)
        perform_backup
        if [ $? -eq 0 ]; then
            verify_backup "${BACKUP_FILE}"
        fi
        ;;
    restore)
        if [ -z "${2}" ]; then
            echo "Usage: $0 restore <backup_file>"
            exit 1
        fi
        restore_backup "$2"
        ;;
    clean)
        clean_old_backups
        ;;
    list)
        echo "Available backups:"
        ls -lh "${BACKUP_DIR}"/sigai_backup_*.sql.gz 2>/dev/null || echo "No backups found"
        ;;
    *)
        echo "Usage: $0 {backup|restore|clean|list}"
        echo "  backup  - Perform database backup (default)"
        echo "  restore - Restore from backup file"
        echo "  clean   - Clean old backups"
        echo "  list    - List available backups"
        exit 1
        ;;
esac
