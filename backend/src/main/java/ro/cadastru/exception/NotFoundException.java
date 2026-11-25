package ro.cadastru.exception;

import java.sql.SQLException;

public class NotFoundException extends RuntimeException {
    public NotFoundException(String message){
        super(message);
    }
}
