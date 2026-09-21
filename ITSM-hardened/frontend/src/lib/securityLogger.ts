/**
 * Security Logger for Client-Side Security Events
 * Implements OWASP A09:2021 - Security Logging and Monitoring
 */

type SecurityEventType = 
  | 'AUTH_FAILURE'
  | 'AUTH_SUCCESS'
  | 'SESSION_EXPIRED'
  | 'PERMISSION_DENIED'
  | 'XSS_ATTEMPT'
  | 'INJECTION_ATTEMPT'
  | 'RATE_LIMIT_EXCEEDED'
  | 'SUSPICIOUS_ACTIVITY'
  | 'DATA_ACCESS';

interface SecurityEvent {
  type: SecurityEventType;
  timestamp: string;
  userId?: string;
  ip?: string;
  userAgent?: string;
  details: Record<string, any>;
  severity: 'low' | 'medium' | 'high' | 'critical';
}

class SecurityLogger {
  private events: SecurityEvent[] = [];
  private maxEvents = 100; // Keep last 100 events in memory
  private endpoint: string = import.meta.env.VITE_SECURITY_LOG_ENDPOINT || '';

  /**
   * Log a security event
   */
  log(event: Omit<SecurityEvent, 'timestamp'>): void {
    const securityEvent: SecurityEvent = {
      ...event,
      timestamp: new Date().toISOString(),
    };

    // Store in memory
    this.events.push(securityEvent);
    if (this.events.length > this.maxEvents) {
      this.events.shift();
    }

    // Log to console in development
    if (import.meta.env.DEV) {
      console.warn('[Security Event]', securityEvent);
    }

    // Send to server if endpoint is configured
    if (this.endpoint) {
      this.sendToServer(securityEvent).catch(err => {
        console.error('Failed to send security event:', err);
      });
    }
  }

  /**
   * Get recent security events
   */
  getEvents(limit: number = 50): SecurityEvent[] {
    return this.events.slice(-limit);
  }

  /**
   * Clear security events
   */
  clearEvents(): void {
    this.events = [];
  }

  /**
   * Send security event to server
   */
  private async sendToServer(event: SecurityEvent): Promise<void> {
    try {
      await fetch(this.endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(event),
        keepalive: true, // Ensure request completes even if page is unloading
      });
    } catch (error) {
      // Silently fail to avoid exposing security logging issues
    }
  }

  /**
   * Detect suspicious patterns in input
   */
  detectSuspiciousInput(input: string): boolean {
    const suspiciousPatterns = [
      /<script/i,           // Script tags
      /javascript:/i,       // JavaScript protocol
      /on\w+\s*=/i,        // Event handlers
      /<iframe/i,          // Iframe tags
      /document\./i,       // Document access
      /window\./i,         // Window access
      /eval\(/i,           // Eval function
      /alert\(/i,          // Alert function
      /<.*?>/i,            // Any HTML tags
      /union\s+select/i,   // SQL injection
      /or\s+1\s*=\s*1/i,   // SQL injection
      /drop\s+table/i,     // SQL injection
      /--/,                // SQL comment
      /\/\*/,              // SQL comment
      /\.\.\//,            // Path traversal
      /%2e%2e%2f/i,        // Encoded path traversal
    ];

    return suspiciousPatterns.some(pattern => pattern.test(input));
  }

  /**
   * Log authentication failure
   */
  logAuthFailure(email: string, reason: string): void {
    this.log({
      type: 'AUTH_FAILURE',
      details: { email, reason },
      severity: 'high',
    });
  }

  /**
   * Log authentication success
   */
  logAuthSuccess(userId: string, email: string): void {
    this.log({
      type: 'AUTH_SUCCESS',
      userId,
      details: { email },
      severity: 'low',
    });
  }

  /**
   * Log session expiration
   */
  logSessionExpiry(userId: string): void {
    this.log({
      type: 'SESSION_EXPIRED',
      userId,
      details: {},
      severity: 'medium',
    });
  }

  /**
   * Log permission denied
   */
  logPermissionDenied(userId: string, resource: string, action: string): void {
    this.log({
      type: 'PERMISSION_DENIED',
      userId,
      details: { resource, action },
      severity: 'medium',
    });
  }

  /**
   * Log XSS attempt
   */
  logXSSAttempt(input: string, context: string): void {
    this.log({
      type: 'XSS_ATTEMPT',
      details: { input, context },
      severity: 'critical',
    });
  }

  /**
   * Log injection attempt
   */
  logInjectionAttempt(input: string, context: string): void {
    this.log({
      type: 'INJECTION_ATTEMPT',
      details: { input, context },
      severity: 'critical',
    });
  }
}

// Export singleton instance
export const securityLogger = new SecurityLogger();
