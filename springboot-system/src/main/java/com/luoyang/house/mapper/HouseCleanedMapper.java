package com.luoyang.house.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.house.entity.HouseCleaned;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.util.List;
import java.util.Map;

/**
 * 清洗后房源数据Mapper接口
 */
@Mapper
public interface HouseCleanedMapper extends BaseMapper<HouseCleaned> {
    
    /**
     * 按区域统计房源数量和均价
     */
    @Select("SELECT district, COUNT(*) as count, AVG(unit_price) as avgPrice, AVG(total_price) as avgTotalPrice " +
            "FROM house_cleaned GROUP BY district ORDER BY count DESC")
    List<Map<String, Object>> getDistrictStats();
    
    /**
     * 按户型统计数量
     */
    @Select("SELECT room_num as roomNum, COUNT(*) as count FROM house_cleaned GROUP BY room_num ORDER BY room_num")
    List<Map<String, Object>> getRoomStats();
    
    /**
     * 按装修等级统计数量
     */
    @Select("SELECT decoration_level as level, COUNT(*) as count FROM house_cleaned GROUP BY decoration_level ORDER BY decoration_level")
    List<Map<String, Object>> getDecorationStats();
    
    /**
     * 按数据来源统计数量
     */
    @Select("SELECT source, COUNT(*) as count FROM house_cleaned GROUP BY source ORDER BY count DESC")
    List<Map<String, Object>> getSourceStats();
    
    /**
     * 获取价格分布统计
     */
    @Select("SELECT " +
            "MIN(total_price) as minPrice, " +
            "MAX(total_price) as maxPrice, " +
            "AVG(total_price) as avgPrice, " +
            "MIN(unit_price) as minUnitPrice, " +
            "MAX(unit_price) as maxUnitPrice, " +
            "AVG(unit_price) as avgUnitPrice " +
            "FROM house_cleaned")
    Map<String, Object> getPriceStats();
}

