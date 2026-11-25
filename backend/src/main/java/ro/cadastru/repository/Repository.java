package ro.cadastru.repository;

import java.util.List;
import java.util.Optional;

public interface Repository<T>  {
     T insert(T entity);
     void update(T entity);
     void delete(int id);
     List<T> findAll();
     Optional<T> findById(int id);

}
