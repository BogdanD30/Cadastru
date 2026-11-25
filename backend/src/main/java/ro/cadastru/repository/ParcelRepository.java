package ro.cadastru.repository;

import ro.cadastru.model.Parcel;

import java.util.List;
import java.util.Optional;

public interface ParcelRepository extends Repository<Parcel> {
    Optional<Parcel> findByCadastralNumber(String cadastralNumber);
    List<Parcel> searchByAddress(String address);
}
