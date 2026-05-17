package com.luoyang.house.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.house.entity.HouseCleaned;
import com.luoyang.house.entity.HouseRaw;
import com.luoyang.house.entity.SysUser;
import com.luoyang.house.service.HouseService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;

import javax.servlet.http.HttpSession;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 主页控制器
 */
@Controller
public class IndexController {
    
    @Autowired
    private HouseService houseService;
    
    /**
     * 检查登录状态
     */
    private SysUser checkLogin(HttpSession session) {
        return (SysUser) session.getAttribute("currentUser");
    }
    
    /**
     * 首页/仪表盘
     */
    @GetMapping("/index")
    public String index(HttpSession session, Model model) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        model.addAttribute("user", user);
        model.addAttribute("stats", houseService.getOverviewStats());
        return "index";
    }
    
    /**
     * 数据可视化页面
     */
    @GetMapping("/visualization")
    public String visualization(HttpSession session, Model model) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        model.addAttribute("user", user);
        return "visualization";
    }
    
    /**
     * 房价预测页面
     */
    @GetMapping("/prediction")
    public String prediction(HttpSession session, Model model) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        model.addAttribute("user", user);
        model.addAttribute("districts", houseService.getAllDistricts());
        return "prediction";
    }
    
    /**
     * 爬虫代码展示页面
     */
    @GetMapping("/crawler")
    public String crawler(HttpSession session, Model model) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        model.addAttribute("user", user);
        return "crawler";
    }
    
    /**
     * 原始数据列表页面
     */
    @GetMapping("/data/raw")
    public String rawData(HttpSession session, Model model,
                         @RequestParam(defaultValue = "1") int page,
                         @RequestParam(defaultValue = "10") int size,
                         @RequestParam(required = false) String keyword) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        Page<HouseRaw> pageData = houseService.pageRawList(page, size, keyword);
        model.addAttribute("user", user);
        model.addAttribute("pageData", pageData);
        model.addAttribute("keyword", keyword);
        return "data-raw";
    }
    
    /**
     * 清洗后数据列表页面
     */
    @GetMapping("/data/cleaned")
    public String cleanedData(HttpSession session, Model model,
                              @RequestParam(defaultValue = "1") int page,
                              @RequestParam(defaultValue = "10") int size,
                              @RequestParam(required = false) String district,
                              @RequestParam(required = false) Integer roomNum,
                              @RequestParam(required = false) Double minPrice,
                              @RequestParam(required = false) Double maxPrice) {
        SysUser user = checkLogin(session);
        if (user == null) {
            return "redirect:/login";
        }
        
        Page<HouseCleaned> pageData = houseService.pageCleanedList(page, size, 
                                                                    district, roomNum, minPrice, maxPrice);
        model.addAttribute("user", user);
        model.addAttribute("pageData", pageData);
        model.addAttribute("districts", houseService.getAllDistricts());
        model.addAttribute("district", district);
        model.addAttribute("roomNum", roomNum);
        model.addAttribute("minPrice", minPrice);
        model.addAttribute("maxPrice", maxPrice);
        return "data-cleaned";
    }
    
    // ==================== API 接口 ====================
    
    /**
     * 获取区域统计数据
     */
    @GetMapping("/api/stats/district")
    @ResponseBody
    public List<Map<String, Object>> getDistrictStats() {
        return houseService.getDistrictStats();
    }
    
    /**
     * 获取户型统计数据
     */
    @GetMapping("/api/stats/room")
    @ResponseBody
    public List<Map<String, Object>> getRoomStats() {
        return houseService.getRoomStats();
    }
    
    /**
     * 获取装修等级统计
     */
    @GetMapping("/api/stats/decoration")
    @ResponseBody
    public List<Map<String, Object>> getDecorationStats() {
        return houseService.getDecorationStats();
    }
    
    /**
     * 获取数据来源统计
     */
    @GetMapping("/api/stats/source")
    @ResponseBody
    public List<Map<String, Object>> getSourceStats() {
        return houseService.getSourceStats();
    }
    
    /**
     * 获取概览统计
     */
    @GetMapping("/api/stats/overview")
    @ResponseBody
    public Map<String, Object> getOverviewStats() {
        return houseService.getOverviewStats();
    }
    
    /**
     * 房价预测接口 (简单线性预测模拟)
     */
    @GetMapping("/api/predict")
    @ResponseBody
    public Map<String, Object> predictPrice(@RequestParam int roomNum,
                                            @RequestParam int hallNum,
                                            @RequestParam double buildingArea,
                                            @RequestParam String floorLevel,
                                            @RequestParam int decorationLevel,
                                            @RequestParam int buildingAge,
                                            @RequestParam String district) {
        Map<String, Object> result = new HashMap<>();
        
        // 基础单价(元/平方米)
        Map<String, Double> basePrices = new HashMap<>();
        basePrices.put("洛龙区", 9000.0);
        basePrices.put("西工区", 8500.0);
        basePrices.put("涧西区", 8000.0);
        basePrices.put("老城区", 7000.0);
        basePrices.put("瀍河区", 6500.0);
        basePrices.put("吉利区", 5500.0);
        basePrices.put("其他", 7000.0);
        
        double basePrice = basePrices.getOrDefault(district, 7000.0);
        
        // 装修系数
        double[] decorationFactors = {0.8, 0.9, 1.0, 1.2};
        double decorationFactor = decorationFactors[Math.min(decorationLevel - 1, 3)];
        
        // 楼层系数
        double floorFactor = 1.0;
        if ("高".equals(floorLevel)) floorFactor = 1.05;
        else if ("低".equals(floorLevel)) floorFactor = 0.95;
        
        // 房龄系数 (每年贬值1%)
        double ageFactor = Math.max(0.7, 1 - buildingAge * 0.01);
        
        // 户型系数
        double roomFactor = 1 + (roomNum - 2) * 0.02;
        
        // 计算单价
        double unitPrice = basePrice * decorationFactor * floorFactor * ageFactor * roomFactor;
        
        // 计算总价
        double totalPrice = unitPrice * buildingArea / 10000;
        
        result.put("success", true);
        result.put("unitPrice", Math.round(unitPrice));
        result.put("totalPrice", Math.round(totalPrice * 100) / 100.0);
        result.put("description", String.format("%d室%d厅, %.0f㎡, %s, %s, 房龄%d年", 
                                                roomNum, hallNum, buildingArea, 
                                                district, getDecorationName(decorationLevel), buildingAge));
        
        return result;
    }
    
    private String getDecorationName(int level) {
        switch (level) {
            case 1: return "毛坯";
            case 2: return "简装";
            case 3: return "精装";
            case 4: return "豪装";
            default: return "未知";
        }
    }
}

