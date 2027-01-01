package com.drakunal.nest;

import static org.junit.Assert.*;

import org.junit.Test;

public class ForkBackupTest {
    @Test
    public void backupCleanupPatternsAreDisjoint() {
        String upstream = BackupStore.backupPrefix("com.drakunal.nest");
        String fork = BackupStore.backupPrefix("com.joydas65.ample");
        assertEquals("Ample-backup-", upstream);
        assertEquals("Ample-Joy-backup-", fork);
        assertFalse(fork.startsWith(upstream));
        assertFalse(upstream.startsWith(fork));
    }
}
