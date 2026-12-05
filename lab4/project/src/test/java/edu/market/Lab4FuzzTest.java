package edu.market;

import com.code_intelligence.jazzer.junit.FuzzTest;
import com.code_intelligence.jazzer.api.FuzzedDataProvider;
import static org.junit.jupiter.api.Assertions.assertTrue;

class Lab4FuzzTest {
    @FuzzTest(maxDuration = "20s")
    void distanceNeverAcceptsInvalidCoordinates(FuzzedDataProvider data) {
        double latitude = data.consumeDouble();
        double longitude = data.consumeDouble();
        try {
            Double result = Geo.distance(latitude, longitude, 0.0, 0.0);
            assertTrue(Double.isFinite(latitude) && Math.abs(latitude) <= 90
                    && Double.isFinite(longitude) && Math.abs(longitude) <= 180,
                    "Invalid coordinate silently accepted");
            assertTrue(result != null && Double.isFinite(result) && result >= 0 && result <= 20016);
        } catch (BusinessException expected) {
            assertTrue(!Double.isFinite(latitude) || Math.abs(latitude) > 90
                    || !Double.isFinite(longitude) || Math.abs(longitude) > 180);
        }
    }
}
