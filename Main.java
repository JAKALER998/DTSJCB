import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

// Supporting type corresponding to C++ Entry struct
class Entry {
    public String name;
    public String tag;
    public String method;
    public String url;
    public int assertions;
    public String lastStatus;
    public Optional<Integer> code;
    public int ttfbMs;
    public String lastRun;

    public Entry(String name, String tag, String method, String url, int assertions,
                 String lastStatus, Optional<Integer> code, int ttfbMs, String lastRun) {
        this.name = name;
        this.tag = tag;
        this.method = method;
        this.url = url;
        this.assertions = assertions;
        this.lastStatus = lastStatus;
        this.code = code;
        this.ttfbMs = ttfbMs;
        this.lastRun = lastRun;
    }
}

// Minimal placeholder implementation for external module geojson_encode
class GeoJsonEncode {
    public static Map<String, Object> buildGeoPayload(String terminalId, double lat, double lon, String network, String timestampUtc) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("type", "Feature");

        Map<String, Object> geometry = new LinkedHashMap<>();
        geometry.put("type", "Point");
        geometry.put("coordinates", Arrays.asList(lon, lat));
        payload.put("geometry", geometry);

        Map<String, Object> properties = new LinkedHashMap<>();
        properties.put("terminal_id", terminalId);
        properties.put("network", network);
        properties.put("timestamp_utc", timestampUtc);
        payload.put("properties", properties);

        return payload;
    }

    public static byte[] canonicalBytes(Map<String, Object> payload) {
        // Deterministic JSON serialization for integrity hashing
        return SimpleJson.serialize(payload).getBytes(StandardCharsets.UTF_8);
    }

    @SuppressWarnings("unchecked")
    public static Object[] verifyTelemetryBytes(byte[] raw) {
        try {
            String jsonStr = new String(raw, StandardCharsets.UTF_8);
            Map<String, Object> payload = (Map<String, Object>) SimpleJson.parse(jsonStr);
            Map<String, Object> props = (Map<String, Object>) payload.get("properties");
            String integrityHash = (String) props.remove("integrity_hash");
            byte[] canonical = canonicalBytes(payload);
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hashBytes = digest.digest(canonical);
            StringBuilder sb = new StringBuilder();
            for (byte b : hashBytes) {
                sb.append(String.format("%02x", b));
            }
            props.put("integrity_hash", integrityHash);
            boolean ok = sb.toString().equals(integrityHash);
            return new Object[]{ok, payload};
        } catch (Exception e) {
            return new Object[]{false, null};
        }
    }
}

class SimpleJson {
    @SuppressWarnings("unchecked")
    public static String serialize(Object obj) {
        if (obj == null) return "null";
        if (obj instanceof String) {
            return "\"" + ((String) obj).replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
        }
        if (obj instanceof Number || obj instanceof Boolean) {
            return obj.toString();
        }
        if (obj instanceof Map) {
            Map<String, Object> map = (Map<String, Object>) obj;
            List<String> keys = new ArrayList<>(map.keySet());
            Collections.sort(keys);
            StringBuilder sb = new StringBuilder("{");
            for (int i = 0; i < keys.size(); i++) {
                if (i > 0) sb.append(", ");
                sb.append("\"").append(keys.get(i)).append("\": ").append(serialize(map.get(keys.get(i))));
            }
            sb.append("}");
            return sb.toString();
        }
        if (obj instanceof List) {
            List<?> list = (List<?>) obj;
            StringBuilder sb = new StringBuilder("[");
            for (int i = 0; i < list.size(); i++) {
                if (i > 0) sb.append(", ");
                sb.append(serialize(list.get(i)));
            }
            sb.append("]");
            return sb.toString();
        }
        return "\"" + obj.toString() + "\"";
    }

    public static Object parse(String s) {
        s = s.trim();
        if (s.startsWith("{") && s.endsWith("}")) {
            Map<String, Object> map = new LinkedHashMap<>();
            String inner = s.substring(1, s.length() - 1).trim();
            if (inner.isEmpty()) return map;
            List<String> pairs = splitTopLevel(inner, ',');
            for (String pair : pairs) {
                int colonIdx = pair.indexOf(':');
                String k = pair.substring(0, colonIdx).trim();
                if (k.startsWith("\"") && k.endsWith("\"")) {
                    k = k.substring(1, k.length() - 1);
                }
                String v = pair.substring(colonIdx + 1).trim();
                map.put(k, parse(v));
            }
            return map;
        } else if (s.startsWith("[") && s.endsWith("]")) {
            List<Object> list = new ArrayList<>();
            String inner = s.substring(1, s.length() - 1).trim();
            if (inner.isEmpty()) return list;
            List<String> items = splitTopLevel(inner, ',');
            for (String item : items) {
                list.add(parse(item.trim()));
            }
            return list;
        } else if (s.startsWith("\"") && s.endsWith("\"")) {
            return s.substring(1, s.length() - 1).replace("\\\"", "\"").replace("\\\\", "\\");
        } else if ("null".equals(s)) {
            return null;
        } else if ("true".equals(s)) {
            return true;
        } else if ("false".equals(s)) {
            return false;
        } else {
            if (s.contains(".")) {
                return Double.parseDouble(s);
            }
            return Long.parseLong(s);
        }
    }

    private static List<String> splitTopLevel(String str, char delimiter) {
        List<String> result = new ArrayList<>();
        int braceDepth = 0;
        int bracketDepth = 0;
        boolean inQuotes = false;
        int start = 0;
        for (int i = 0; i < str.length(); i++) {
            char c = str.charAt(i);
            if (c == '\"' && (i == 0 || str.charAt(i - 1) != '\\')) {
                inQuotes = !inQuotes;
            } else if (!inQuotes) {
                if (c == '{') braceDepth++;
                else if (c == '}') braceDepth--;
                else if (c == '[') bracketDepth++;
                else if (c == ']') bracketDepth--;
                else if (c == delimiter && braceDepth == 0 && bracketDepth == 0) {
                    result.add(str.substring(start, i));
                    start = i + 1;
                }
            }
        }
        result.add(str.substring(start));
        return result;
    }
}

class ZoneRegistry {
    public static final Map<String, Map<String, Object>> ZONE_REGISTRY;

    static {
        Map<String, Map<String, Object>> m = new LinkedHashMap<>();

        m.put("90210", createZone("Beverly Hills", "California", 34.0901, -118.4065));
        m.put("10025", createZone("New York", "New York", 40.7975, -73.9683));
        m.put("84101", createZone("Salt Lake City", "Utah", 40.7559, -111.8967));
        m.put("84102", createZone("Salt Lake City", "Utah", 40.76, -111.8627));
        m.put("84103", createZone("Salt Lake City", "Utah", 40.7776, -111.8749));
        m.put("84104", createZone("Salt Lake City", "Utah", 40.7499, -111.926));
        m.put("84105", createZone("Salt Lake City", "Utah", 40.7372, -111.8581));
        m.put("84106", createZone("Salt Lake City", "Utah", 40.7056, -111.8548));
        m.put("84107", createZone("Salt Lake City", "Utah", 40.6568, -111.8904));
        m.put("84108", createZone("Salt Lake City", "Utah", 40.7371, -111.8258));
        m.put("84109", createZone("Salt Lake City", "Utah", 40.7043, -111.8142));
        m.put("84110", createZone("Salt Lake City", "Utah", 40.6681, -111.9083));
        m.put("84111", createZone("Salt Lake City", "Utah", 40.7548, -111.881));
        m.put("84112", createZone("Salt Lake City", "Utah", 40.7659, -111.8403));
        m.put("84113", createZone("Salt Lake City", "Utah", 40.7658, -111.8364));
        m.put("84114", createZone("Salt Lake City", "Utah", 40.6681, -111.9083));
        m.put("84115", createZone("Salt Lake City", "Utah", 40.7145, -111.8931));

        ZONE_REGISTRY = Collections.unmodifiableMap(m);
    }

    private static Map<String, Object> createZone(String city, String state, double lat, double lon) {
        Map<String, Object> zone = new LinkedHashMap<>();
        zone.put("city", city);
        zone.put("state", state);
        zone.put("lat", lat);
        zone.put("lon", lon);
        return zone;
    }

    public static final double DEFAULT_ZONE_MULTIPLIER = 1.0;
    public static final Map<String, Double> zoneMultipliers = new HashMap<>();

    public static Map<String, Object> getZone(String zipCode) {
        if (!ZONE_REGISTRY.containsKey(zipCode)) {
            throw new RuntimeException(new NoSuchFieldException("unknown zip code: " + zipCode));
        }
        return ZONE_REGISTRY.get(zipCode);
    }

    public static void setZoneMultiplier(String zipCode, double multiplier) {
        if (!ZONE_REGISTRY.containsKey(zipCode)) {
            throw new IllegalArgumentException("unknown zip code: " + zipCode);
        }
        if (multiplier < 0) {
            throw new IllegalArgumentException("multiplier must be non-negative");
        }
        zoneMultipliers.put(zipCode, multiplier);
    }

    public static double getZoneMultiplier(String zipCode) {
        return zoneMultipliers.getOrDefault(zipCode, DEFAULT_ZONE_MULTIPLIER);
    }

    public static Map<String, Object> buildZoneEvent(String zipCode, String terminalId) {
        return buildZoneEvent(zipCode, terminalId, "NYCE", null, null);
    }

    public static Map<String, Object> buildZoneEvent(String zipCode, String terminalId, Double amount) {
        return buildZoneEvent(zipCode, terminalId, "NYCE", null, amount);
    }

    public static Map<String, Object> buildZoneEvent(String zipCode, String terminalId, String network, String timestampUtc, Double amount) {
        Map<String, Object> zone = getZone(zipCode);
        double multiplier = getZoneMultiplier(zipCode);
        double lat = ((Number) zone.get("lat")).doubleValue();
        double lon = ((Number) zone.get("lon")).doubleValue();

        Map<String, Object> payload = GeoJsonEncode.buildGeoPayload(terminalId, lat, lon, network, timestampUtc);
        @SuppressWarnings("unchecked")
        Map<String, Object> properties = (Map<String, Object>) payload.get("properties");
        properties.put("zip_code", zipCode);
        properties.put("city", zone.get("city"));
        properties.put("state", zone.get("state"));
        properties.put("zone_multiplier", multiplier);

        if (amount != null) {
            double rounded = BigDecimal.valueOf(amount * multiplier)
                    .setScale(6, RoundingMode.HALF_UP)
                    .doubleValue();
            properties.put("amount", rounded);
        }
        return payload;
    }

    public static byte[] buildZoneEventBytes(String zipCode, String terminalId, String network, String timestampUtc, Double amount) {
        try {
            Map<String, Object> payload = buildZoneEvent(zipCode, terminalId, network, timestampUtc, amount);
            @SuppressWarnings("unchecked")
            Map<String, Object> properties = (Map<String, Object>) payload.get("properties");

            byte[] canonical = GeoJsonEncode.canonicalBytes(payload);
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(canonical);

            StringBuilder hex = new StringBuilder();
            for (byte b : hash) {
                hex.append(String.format("%02x", b));
            }
            properties.put("integrity_hash", hex.toString());
            return SimpleJson.serialize(payload).getBytes(StandardCharsets.UTF_8);
        } catch (NoSuchAlgorithmException e) {
            throw new RuntimeException(e);
        }
    }

    public static void writeZippedRegistry(String path) throws IOException {
        try (java.io.FileOutputStream fos = new java.io.FileOutputStream(path);
             ZipOutputStream zos = new ZipOutputStream(fos)) {
            ZipEntry entry = new ZipEntry("zone_registry.json");
            zos.putNextEntry(entry);
            byte[] data = SimpleJson.serialize(ZONE_REGISTRY).getBytes(StandardCharsets.UTF_8);
            zos.write(data, 0, data.length);
            zos.closeEntry();
        }
    }
}

public class Main {
    public static void main(String[] args) {
        // Translation of C++ main()
        List<Entry> entries = Arrays.asList(
            new Entry(
                "EMERGENCY CASH SUPPORT",
                "",
                "GET",
                "https://www.visa.com/TAIWAN",
                1,
                "failing",
                Optional.of(404),
                131,
                "Dec 5, 16:23"
            ),
            new Entry(
                "JACK B. STICKELS",
                "CAPCOM-BANK(SNK-BANKING)",
                "OPTIONS",
                "https://www.pornhub.com/model",
                2,
                "error",
                Optional.empty(),
                1,
                "Dec 5, 16:40"
            )
        );

        for (Entry entry : entries) {
            System.out.println(entry.name + " | " + entry.method + " | " + entry.url
                    + " | status: " + entry.lastStatus);
        }

        // Translation of zip_registry.py execution block (__main__)
        for (String z : new String[]{"90210", "10025", "84101"}) {
            byte[] raw = ZoneRegistry.buildZoneEventBytes(z, "ATM-001", "NYCE", null, 100.0);
            Object[] res = GeoJsonEncode.verifyTelemetryBytes(raw);
            boolean ok = (Boolean) res[0];
            @SuppressWarnings("unchecked")
            Map<String, Object> payload = (Map<String, Object>) res[1];
            @SuppressWarnings("unchecked")
            Map<String, Object> props = (Map<String, Object>) payload.get("properties");
            @SuppressWarnings("unchecked")
            Map<String, Object> geometry = (Map<String, Object>) payload.get("geometry");
            System.out.println(z + " " + props.get("city") + " " + props.get("state") + " "
                    + geometry.get("coordinates") + " " + props.get("amount") + " verified=" + ok);
        }
    }
}
