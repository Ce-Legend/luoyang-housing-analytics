package com.luoyang.house.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 二手房原始数据实体类
 */
@Data
@TableName("house_raw")
public class HouseRaw {
    
    @TableId(type = IdType.AUTO)
    private Integer id;
    
    /**
     * 小区名称
     */
    private String community;
    
    /**
     * 所在区域
     */
    private String district;
    
    /**
     * 户型
     */
    private String houseType;
    
    /**
     * 建筑面积
     */
    private BigDecimal buildingArea;
    
    /**
     * 朝向
     */
    private String orientation;
    
    /**
     * 楼层信息
     */
    private String floor;
    
    /**
     * 总价(万元)
     */
    private BigDecimal totalPrice;
    
    /**
     * 单价(元/平方米)
     */
    private BigDecimal unitPrice;
    
    /**
     * 数据来源
     */
    private String source;
    
    /**
     * 创建时间
     */
    private LocalDateTime createdAt;
    
    // ===== 辅助方法 =====
    
    public String getTitle() {
        return community;
    }
    
    public String getArea() {
        return district;
    }
    
    public LocalDateTime getCrawlTime() {
        return createdAt;
    }
}

