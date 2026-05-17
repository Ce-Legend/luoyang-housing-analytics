package com.luoyang.house.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.luoyang.house.entity.HouseCleaned;
import com.luoyang.house.entity.HouseRaw;
import com.luoyang.house.mapper.HouseCleanedMapper;
import com.luoyang.house.mapper.HouseRawMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 房源服务类
 */
@Service
public class HouseService extends ServiceImpl<HouseCleanedMapper, HouseCleaned> {
    
    @Autowired
    private HouseRawMapper houseRawMapper;
    
    @Autowired
    private HouseCleanedMapper houseCleanedMapper;
    
    /**
     * 分页查询原始数据
     */
    public Page<HouseRaw> pageRawList(int pageNum, int pageSize, String keyword) {
        Page<HouseRaw> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<HouseRaw> wrapper = new LambdaQueryWrapper<>();
        if (keyword != null && !keyword.isEmpty()) {
            wrapper.like(HouseRaw::getCommunity, keyword)
                   .or()
                   .like(HouseRaw::getDistrict, keyword);
        }
        wrapper.orderByDesc(HouseRaw::getCreatedAt);
        return houseRawMapper.selectPage(page, wrapper);
    }
    
    /**
     * 分页查询清洗后数据
     */
    public Page<HouseCleaned> pageCleanedList(int pageNum, int pageSize, 
                                               String district, Integer roomNum,
                                               Double minPrice, Double maxPrice) {
        Page<HouseCleaned> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<HouseCleaned> wrapper = new LambdaQueryWrapper<>();
        
        if (district != null && !district.isEmpty()) {
            wrapper.eq(HouseCleaned::getDistrict, district);
        }
        if (roomNum != null) {
            wrapper.eq(HouseCleaned::getRoomNum, roomNum);
        }
        if (minPrice != null) {
            wrapper.ge(HouseCleaned::getTotalPrice, minPrice);
        }
        if (maxPrice != null) {
            wrapper.le(HouseCleaned::getTotalPrice, maxPrice);
        }
        
        wrapper.orderByDesc(HouseCleaned::getCreatedAt);
        return page(page, wrapper);
    }
    
    /**
     * 获取统计概览数据
     */
    public Map<String, Object> getOverviewStats() {
        Map<String, Object> stats = new HashMap<>();
        
        // 总数据量
        stats.put("totalRaw", houseRawMapper.selectCount(null));
        stats.put("totalCleaned", houseCleanedMapper.selectCount(null));
        
        // 价格统计
        Map<String, Object> priceStats = houseCleanedMapper.getPriceStats();
        if (priceStats != null) {
            stats.putAll(priceStats);
        }
        
        return stats;
    }
    
    /**
     * 获取区域统计数据
     */
    public List<Map<String, Object>> getDistrictStats() {
        return houseCleanedMapper.getDistrictStats();
    }
    
    /**
     * 获取户型统计数据
     */
    public List<Map<String, Object>> getRoomStats() {
        return houseCleanedMapper.getRoomStats();
    }
    
    /**
     * 获取装修等级统计
     */
    public List<Map<String, Object>> getDecorationStats() {
        return houseCleanedMapper.getDecorationStats();
    }
    
    /**
     * 获取数据来源统计
     */
    public List<Map<String, Object>> getSourceStats() {
        return houseCleanedMapper.getSourceStats();
    }
    
    /**
     * 获取所有区域列表
     */
    public List<String> getAllDistricts() {
        LambdaQueryWrapper<HouseCleaned> wrapper = new LambdaQueryWrapper<>();
        wrapper.select(HouseCleaned::getDistrict).groupBy(HouseCleaned::getDistrict);
        return listObjs(wrapper, obj -> (String) obj);
    }
}

