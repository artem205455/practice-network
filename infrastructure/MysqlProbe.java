import java.sql.DriverManager;
import java.sql.SQLException;

/** Uses only a CI-created scratch database; no production credentials. */
public class MysqlProbe {
    public static void main(String[] args) throws SQLException {
        String url = required("CI_MYSQL_URL");
        if (!url.startsWith("jdbc:mysql://127.0.0.1:")) {
            throw new IllegalArgumentException("Only local CI database allowed");
        }
        try (var connection = DriverManager.getConnection(url, required("CI_MYSQL_USER"), required("CI_MYSQL_PASSWORD"));
             var stmt = connection.createStatement()) {
            stmt.execute("CREATE TEMPORARY TABLE practice_ci_probe(id INT PRIMARY KEY, payload VARCHAR(32))");
            connection.setAutoCommit(false);
            try (var insert = connection.prepareStatement("INSERT INTO practice_ci_probe VALUES (?,?)")) {
                insert.setInt(1, 1);
                insert.setString(2, "practice-ci");
                if (insert.executeUpdate() != 1) throw new AssertionError("insert failed");
            }
            connection.commit();
            try (var rs = stmt.executeQuery("SELECT payload FROM practice_ci_probe WHERE id=1")) {
                if (!rs.next() || !"practice-ci".equals(rs.getString(1))) throw new AssertionError("read failed");
            }
            stmt.execute("DELETE FROM practice_ci_probe");
            connection.rollback();
            try (var rs = stmt.executeQuery("SELECT COUNT(*) FROM practice_ci_probe")) {
                if (!rs.next() || rs.getInt(1)!=1) throw new AssertionError("rollback failed");
            }
            System.out.println("MySQL JDBC connection, write, read and rollback passed.");
        }
    }

    private static String required(String key) {
        String value = System.getenv(key);
        if (value == null || value.isBlank()) throw new IllegalStateException("Missing " + key);
        return value;
    }
}
