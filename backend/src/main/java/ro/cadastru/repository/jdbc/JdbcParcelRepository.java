package ro.cadastru.repository.jdbc;

import ro.cadastru.config.ConnectionFactory;
import ro.cadastru.exception.RepositoryException;
import ro.cadastru.model.LandUse;
import ro.cadastru.model.Parcel;
import ro.cadastru.repository.ParcelRepository;

import java.sql.*;
import java.util.List;
import java.util.Optional;


public class JdbcParcelRepository implements ParcelRepository {

    private final ConnectionFactory factory;

    public JdbcParcelRepository(ConnectionFactory factory) {
        this.factory = factory;

    }

    @Override
    public Optional<Parcel> findByCadastralNumber(String cadastralNumber) {
        return Optional.empty();
    }

    @Override
    public List<Parcel> searchByAddress(String address) {
        return List.of();
    }

    @Override
    public Parcel insert(Parcel entity) {
        String sql = "INSERT INTO parcel (cadastral_number, address, size_sqm, land_use_id) VALUES (?,?,?,?) RETURNING id";
        try(Connection c= factory.getConnection();
            PreparedStatement s=c.prepareStatement(sql)){
            s.setString(1,entity.getCadastralNumber());
            s.setString(2, entity.getAddress());
            s.setBigDecimal(3,entity.getSizeSqm());
            s.setInt(4,entity.getLandUse().id());
            try(ResultSet r=s.executeQuery()){
               r.next();
               return new Parcel(r.getInt("id"), entity.getCadastralNumber(), entity.getAddress(), entity.getSizeSqm(),entity.getLandUse());
            }
        }catch(SQLException e){
            throw new RepositoryException("Could not insert parcel "+entity.getCadastralNumber(),e);
        }

    }

    @Override
    public void update(Parcel entity) {

    }

    @Override
    public void delete(int id) {

    }

    @Override
    public List<Parcel> findAll() {
        return List.of();
    }

    @Override
    public Optional<Parcel> findById(int id) {
        String sql = "SELECT p.id, p.cadastral_number, p.address, p.size_sqm, lu.id AS land_use_id, lu.name AS land_use_name FROM parcel p JOIN land_use lu ON lu.id=p.land_use_id WHERE p.id = ?";
        try (Connection c = factory.getConnection();
             PreparedStatement s = c.prepareStatement(sql)) {
            s.setInt(1, id);
            try (ResultSet r = s.executeQuery()) {
                if (!r.next()) {
                    return Optional.empty();
                }
                LandUse landUse= new LandUse(r.getInt("land_use_id"), r.getString("land_use_name"));
                Parcel parcel = new Parcel(r.getInt("id"), r.getString("cadastral_number"), r.getString("address"), r.getBigDecimal("size_sqm"),landUse);
                return Optional.of(parcel);
            }
        } catch (SQLException e) {
            throw new RepositoryException("Could not find parcel " + id, e);
        }
    }
}