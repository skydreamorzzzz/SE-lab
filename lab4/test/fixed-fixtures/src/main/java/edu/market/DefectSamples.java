package edu.market;

import java.io.FileInputStream;
import java.io.IOException;

public final class DefectSamples {
    private DefectSamples() { }

    public static int nullLength(String value) {
        return value != null && !value.isEmpty() ? 1 : 0;
    }

    public static int firstByte(String file) throws IOException {
        try (FileInputStream stream = new FileInputStream(file)) {
            return stream.read();
        }
    }

    public static boolean isAdmin(String role) {
        return "ADMIN".equals(role);
    }
}
