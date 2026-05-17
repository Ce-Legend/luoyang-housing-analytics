package com.luoyang.house.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.luoyang.house.entity.SysUser;
import com.luoyang.house.mapper.SysUserMapper;
import org.springframework.stereotype.Service;

/**
 * 用户服务类
 */
@Service
public class UserService extends ServiceImpl<SysUserMapper, SysUser> {
    
    /**
     * 用户登录
     */
    public SysUser login(String username, String password) {
        LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(SysUser::getUsername, username)
               .eq(SysUser::getPassword, password)
               .eq(SysUser::getStatus, 1);
        return getOne(wrapper);
    }
    
    /**
     * 根据用户名查询
     */
    public SysUser getByUsername(String username) {
        LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(SysUser::getUsername, username);
        return getOne(wrapper);
    }
    
    /**
     * 分页查询用户列表
     */
    public Page<SysUser> pageList(int pageNum, int pageSize, String keyword) {
        Page<SysUser> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<>();
        if (keyword != null && !keyword.isEmpty()) {
            wrapper.like(SysUser::getUsername, keyword)
                   .or()
                   .like(SysUser::getNickname, keyword);
        }
        wrapper.orderByDesc(SysUser::getCreateTime);
        return page(page, wrapper);
    }
    
    /**
     * 注册新用户
     */
    public boolean register(String username, String password, String nickname) {
        // 检查用户名是否存在
        if (getByUsername(username) != null) {
            return false;
        }
        
        SysUser user = new SysUser();
        user.setUsername(username);
        user.setPassword(password);
        user.setNickname(nickname);
        user.setRole("USER");
        user.setStatus(1);
        return save(user);
    }
}

