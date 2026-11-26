package ro.cadastru;
import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Optional;

import ro.cadastru.config.ConnectionFactory;
import ro.cadastru.model.LandUse;
import ro.cadastru.model.Parcel;
import ro.cadastru.repository.jdbc.JdbcParcelRepository;

public class Main {
    public static void main(String[] args) {
        JdbcParcelRepository repo = new JdbcParcelRepository(ConnectionFactory.getInstance());
        LandUse residential = new LandUse(2, "Residential");
        Parcel newParcel = new Parcel(null,
                "TEST-1", "Main St 5",
                new BigDecimal("450.00"),
                residential);
        Parcel saved = repo.insert(newParcel);
        Optional<Parcel> found = repo.findById(saved.getId());
        System.out.println("before: " + newParcel);
        System.out.println("saved:  " + saved);
        System.out.println("found:  " + found);
    }
}