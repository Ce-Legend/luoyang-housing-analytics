package com.luoyang.house;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 洛阳市二手房分析系统启动类
 */
@SpringBootApplication
@MapperScan("com.luoyang.house.mapper")
public class HouseApplication {

    public static void main(String[] args) {
        SpringApplication.run(HouseApplication.class, args);
        System.out.println("==============================================");
        System.out.println("   洛阳市二手房分析系统启动成功!");
        System.out.println("   访问地址: http://localhost:8080");
        System.out.println("==============================================");
    }
}

