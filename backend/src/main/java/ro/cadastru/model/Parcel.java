package ro.cadastru.model;
import java.math.BigDecimal;

public class Parcel {
    private final Integer id;
    private final String cadastralNumber;
    private String address;
    private BigDecimal sizeSqm;
    private final LandUse landUse;

    public Parcel(Integer id,String cadastralNumber,String address,BigDecimal sizeSqm,LandUse landUse){
        this.id=id;
        this.cadastralNumber=cadastralNumber;
        this.address=address;
        this.sizeSqm=sizeSqm;
        this.landUse=landUse;

    }

    public Integer getId() {
        return id;
    }

    public LandUse getLandUse() {
        return landUse;
    }

    public BigDecimal getSizeSqm() {
        return sizeSqm;
    }

    public void setSizeSqm(BigDecimal sizeSqm) {
        this.sizeSqm = sizeSqm;
    }

    public String getAddress() {
        return address;
    }

    public void setAddress(String address) {
        this.address = address;
    }

    public String getCadastralNumber() {
        return cadastralNumber;
    }

    @Override
    public String toString() {
        return "Parcel{" +
                "id=" + id +
                ", cadastralNumber='" + cadastralNumber + '\'' +
                ", address='" + address + '\'' +
                ", sizeSqm=" + sizeSqm +
                ", landUse=" + landUse +
                '}';
    }
}
