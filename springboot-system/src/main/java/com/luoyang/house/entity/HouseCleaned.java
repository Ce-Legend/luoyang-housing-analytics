package com.luoyang.house.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 二手房清洗后数据实体类
 */
@Data
@TableName("house_cleaned")
public class HouseCleaned {
    
    @TableId(type = IdType.AUTO)
    private Integer id;
    
    /**
     * 原始数据ID
     */
    private Integer rawId;
    
    /**
     * 小区名称
     */
    private String community;
    
    /**
     * 行政区
     */
    private String district;
    
    /**
     * 户型
     */
    private String houseType;
    
    /**
     * 房间数
     */
    private Integer roomNum;
    
    /**
     * 厅数
     */
    private Integer hallNum;
    
    /**
     * 卫生间数
     */
    private Integer bathroomNum;
    
    /**
     * 建筑面积
     */
    private BigDecimal buildingArea;
    
    /**
     * 楼层高低
     */
    private String floorLevel;
    
    /**
     * 总楼层数
     */
    private Integer totalFloor;
    
    /**
     * 朝向
     */
    private String orientation;
    
    /**
     * 装修等级 (1-4)
     */
    private Integer decorationLevel;
    
    /**
     * 房龄
     */
    private Integer buildingAge;
    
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
    
    /**
     * 获取户型描述
     */
    public String getHouseTypeDesc() {
        return roomNum + "室" + hallNum + "厅" + bathroomNum + "卫";
    }
    
    /**
     * 获取装修等级描述
     */
    public String getDecorationDesc() {
        switch (decorationLevel) {
            case 1: return "毛坯";
            case 2: return "简装";
            case 3: return "精装";
            case 4: return "豪装";
            default: return "未知";
        }
    }
}

