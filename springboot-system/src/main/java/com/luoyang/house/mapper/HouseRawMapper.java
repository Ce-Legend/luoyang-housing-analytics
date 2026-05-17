package com.luoyang.house.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.house.entity.HouseRaw;
import org.apache.ibatis.annotations.Mapper;

/**
 * 原始房源数据Mapper接口
 */
@Mapper
public interface HouseRawMapper extends BaseMapper<HouseRaw> {
}

