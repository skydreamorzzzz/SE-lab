package edu.market;

import java.io.FileInputStream;
import java.io.IOException;

/** Deliberately unsafe analysis samples, excluded from the application. */
public final class DefectSamples {
    private DefectSamples() { }

    public static int nullLength(String value) {
        if (value == null && value.length() > 0) {
            return 1;
        }
        return 0;
    }

    public static int firstByte(String file) throws IOException {
        FileInputStream stream = new FileInputStream(file);
        return stream.read();
    }

    public static boolean isAdmin(String role) {
        return role == "ADMIN";
    }
}
